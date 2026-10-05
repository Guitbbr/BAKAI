"""Parser -> Schema -> Rules -> Findings -> Report. CSV first; XLSX extension point."""
import csv, io, math, re, statistics
from dataclasses import dataclass, field
from datetime import datetime
from decimal import Decimal, InvalidOperation
from typing import Protocol
@dataclass
class ParsedFile:
    headers:list
    rows:list
    encoding:str
    delimiter:str
class Parser(Protocol):
    def parse(self,data:bytes)->ParsedFile: ...
class CSVParser:
    def parse(self,data):
        if len(data)>2_000_000:raise ValueError('Max file size 2 MB')
        if b'\x00' in data:raise ValueError('Binary/UTF-16 input unsupported')
        encoding='utf-8-sig'
        try:text=data.decode(encoding)
        except UnicodeDecodeError:encoding='cp1252';text=data.decode(encoding)
        if not text:raise ValueError('Empty file')
        try:delimiter=csv.Sniffer().sniff(text[:8192],delimiters=',;\t|').delimiter
        except csv.Error:delimiter=';' if ';' in text.split('\n')[0] else ','
        reader=csv.reader(io.StringIO(text,newline=''),delimiter=delimiter,strict=True)
        try:headers=next(reader)
        except StopIteration:raise ValueError('Empty file')
        rows=[]
        for row in reader:
            rows.append(row)
            if len(rows)>50000:raise ValueError('Max 50000 rows')
        return ParsedFile(headers,rows,encoding,delimiter)
@dataclass
class Schema:
    types:dict=field(default_factory=dict)
    id_column:str|None=None
    def validate(self,headers):
        if not headers or any(not h.strip() for h in headers) or len(set(headers))!=len(headers):raise ValueError('Empty or duplicate headers')
        if not isinstance(self.types,dict) or any(v not in ('string','integer','number','date') for v in self.types.values()):raise ValueError('Invalid schema')
        if set(self.types)-set(headers) or (self.id_column and self.id_column not in headers):raise ValueError('Configured column missing')
@dataclass
class Findings:
    items:list=field(default_factory=list)
    total:int=0
    counts:dict=field(default_factory=dict)
    def add(self,row,kind,column=None):
        self.total+=1;self.counts[kind]=self.counts.get(kind,0)+1
        if len(self.items)<1000:self.items.append({'row':row,'kind':kind,'column':column})
class Rules:
    def run(self,parsed,schema):
        findings=Findings();seen=set();ids=set();empty=0
        numbers={h:[] for h,t in schema.types.items() if t in ('integer','number')}
        for index,row in enumerate(parsed.rows,2):
            if not row or all(not v.strip() for v in row):empty+=1;findings.add(index,'empty_row');continue
            if len(row)!=len(parsed.headers):findings.add(index,'column_count');continue
            key=tuple(row)
            if key in seen:findings.add(index,'duplicate_row')
            seen.add(key);values=dict(zip(parsed.headers,row))
            if schema.id_column:
                value=values[schema.id_column].strip()
                if value and value in ids:findings.add(index,'duplicate_id',schema.id_column)
                if value:ids.add(value)
            for h,v in values.items():
                if not v.strip():findings.add(index,'missing_value',h);continue
                typ=schema.types.get(h,'string')
                try:
                    if typ=='date':
                        if not re.fullmatch(r'\d{4}-\d{2}-\d{2}',v):raise ValueError()
                        datetime.strptime(v,'%Y-%m-%d')
                    if typ in ('number','integer'):
                        n=Decimal(v.strip().replace(',','.') if parsed.delimiter!=',' else v.strip())
                        if not n.is_finite() or (typ=='integer' and n!=n.to_integral_value()) or not math.isfinite(float(n)):raise ValueError()
                        numbers[h].append(float(n))
                except (ValueError,InvalidOperation,OverflowError):findings.add(index,'invalid_date' if typ=='date' else 'invalid_numeric_type',h)
        return findings,numbers,empty
class Report:
    def build(self,parsed,findings,numbers,empty):
        return {'product':'BAKAI DATA CHECK','adapter':'csv','encoding':parsed.encoding,'delimiter':parsed.delimiter,'headers':parsed.headers,
                'rows':len(parsed.rows),'empty_rows':empty,'anomalies':findings.items,'findings_total':findings.total,'finding_counts':findings.counts,
                'exceptions_truncated':findings.total>len(findings.items),'review_status':'HUMAN_REVIEW_REQUIRED',
                'statistics':{h:{'count':len(v),'min':min(v) if v else None,'max':max(v) if v else None,'mean':statistics.mean(v) if v else None} for h,v in numbers.items()}}
class DataCheck:
    parsers={'.csv':CSVParser()}
    future_formats={'.xlsx':'NOT_IMPLEMENTED'}
    def inspect(self,data,suffix='.csv',schema=None,id_column=None):
        if suffix not in self.parsers:raise ValueError('Unsupported file type')
        parsed=self.parsers[suffix].parse(data);rules_schema=Schema(schema or {},id_column);rules_schema.validate(parsed.headers)
        findings,numbers,empty=Rules().run(parsed,rules_schema)
        return Report().build(parsed,findings,numbers,empty)
