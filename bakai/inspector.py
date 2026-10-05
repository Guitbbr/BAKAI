import csv, io, statistics
from datetime import datetime
from decimal import Decimal, InvalidOperation
class CSVAdapter:
    def inspect(self,data,schema=None,id_column=None):
        if len(data)>2_000_000:raise ValueError('Max file size 2 MB')
        if b'\x00' in data:raise ValueError('Binary/UTF-16 input unsupported')
        encoding='utf-8-sig'
        try:text=data.decode(encoding)
        except UnicodeDecodeError:encoding='cp1252';text=data.decode(encoding)
        try:delimiter=csv.Sniffer().sniff(text[:8192],delimiters=',;\t|').delimiter
        except csv.Error:delimiter=';' if ';' in text.split('\n')[0] else ','
        reader=csv.reader(io.StringIO(text,newline=''),delimiter=delimiter,strict=True)
        try:headers=next(reader)
        except StopIteration:raise ValueError('Empty file')
        if not headers or any(not h.strip() for h in headers) or len(set(headers))!=len(headers):raise ValueError('Empty or duplicate headers')
        schema=schema or {}
        if not isinstance(schema,dict) or any(t not in ('string','integer','number','date') for t in schema.values()):raise ValueError('Invalid schema')
        if set(schema)-set(headers) or (id_column and id_column not in headers):raise ValueError('Configured column missing')
        anomalies=[];seen=set();ids=set();numbers={h:[] for h,t in schema.items() if t in ('integer','number')};count=0;empty=0
        def issue(row,kind,column=None):
            if len(anomalies)<1000:anomalies.append({'row':row,'kind':kind,'column':column})
        for index,row in enumerate(reader,2):
            count+=1
            if count>50000:raise ValueError('Max 50000 rows')
            if not row or all(not v.strip() for v in row):empty+=1;issue(index,'empty_row');continue
            if len(row)!=len(headers):issue(index,'column_count');continue
            key=tuple(row)
            if key in seen:issue(index,'duplicate_row')
            seen.add(key)
            values=dict(zip(headers,row))
            if id_column:
                value=values[id_column].strip()
                if value and value in ids:issue(index,'duplicate_id',id_column)
                if value:ids.add(value)
            for h,v in values.items():
                if not v.strip():issue(index,'missing_value',h);continue
                typ=schema.get(h,'string')
                try:
                    if typ=='date':datetime.strptime(v,'%Y-%m-%d')
                    if typ in ('number','integer'):
                        # Explicit decimal comma when the CSV delimiter is not a comma. No ambiguous thousands guessing.
                        n=Decimal(v.strip().replace(',','.') if delimiter!=',' else v.strip())
                        if not n.is_finite() or (typ=='integer' and n!=n.to_integral_value()):raise ValueError()
                        numbers[h].append(float(n))
                except (ValueError,InvalidOperation):issue(index,'invalid_date' if typ=='date' else 'invalid_numeric_type',h)
        return {'adapter':'csv','encoding':encoding,'delimiter':delimiter,'headers':headers,'rows':count,'empty_rows':empty,
                'anomalies':anomalies,'exceptions_truncated':len(anomalies)==1000,'review_status':'HUMAN_REVIEW_REQUIRED',
                'statistics':{h:{'count':len(v),'min':min(v) if v else None,'max':max(v) if v else None,'mean':statistics.mean(v) if v else None} for h,v in numbers.items()}}
class FileInspector:
    adapters={'.csv':CSVAdapter()}
    def inspect(self,data,suffix='.csv',**config):
        if suffix not in self.adapters:raise ValueError('Unsupported file type')
        return self.adapters[suffix].inspect(data,**config)
