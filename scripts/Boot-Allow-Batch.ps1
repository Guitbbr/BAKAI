$ErrorActionPreference='Stop'
$bakaiRoot=Split-Path $PSScriptRoot -Parent
$bakaiBoot=Join-Path $bakaiRoot 'data\boot'
$bakaiAdmin=[Security.Principal.WindowsIdentity]::GetCurrent()
if(-not ([Security.Principal.WindowsPrincipal]::new($bakaiAdmin)).IsInRole([Security.Principal.WindowsBuiltInRole]::Administrator)){throw 'Execute na janela Administrador.'}
$bakaiTask=Get-ScheduledTask -TaskName 'BAKAI-Worker-01'
$bakaiSid=([Security.Principal.NTAccount]::new($bakaiTask.Principal.UserId)).Translate([Security.Principal.SecurityIdentifier]).Value
$bakaiGroups=Get-Content (Join-Path $bakaiBoot 'runtime-groups.json') -Raw | ConvertFrom-Json
if($bakaiGroups.sid -ne $bakaiSid){throw 'Runtime identity mismatch; no changes.'}
Add-Type -TypeDefinition @'
using System;
using System.ComponentModel;
using System.Runtime.InteropServices;
using System.Security.Principal;
public static class BakaiBatchRight {
 [StructLayout(LayoutKind.Sequential)] struct OA { public uint Length; public IntPtr RootDirectory,ObjectName; public uint Attributes; public IntPtr SecurityDescriptor,SecurityQualityOfService; }
 [StructLayout(LayoutKind.Sequential)] struct US { public ushort Length,MaximumLength; public IntPtr Buffer; }
 [DllImport("advapi32.dll")] static extern uint LsaOpenPolicy(IntPtr n,ref OA a,uint access,out IntPtr h);
 [DllImport("advapi32.dll")] static extern uint LsaEnumerateAccountRights(IntPtr h,IntPtr sid,out IntPtr rights,out uint count);
 [DllImport("advapi32.dll")] static extern uint LsaAddAccountRights(IntPtr h,IntPtr sid,US[] rights,uint count);
 [DllImport("advapi32.dll")] static extern uint LsaClose(IntPtr h);
 [DllImport("advapi32.dll")] static extern uint LsaFreeMemory(IntPtr p);
 [DllImport("advapi32.dll")] static extern uint LsaNtStatusToWinError(uint s);
 static void Check(uint s){if(s!=0)throw new Win32Exception((int)LsaNtStatusToWinError(s));}
 static IntPtr Open(uint access){var a=new OA();a.Length=(uint)Marshal.SizeOf<OA>();IntPtr h;Check(LsaOpenPolicy(IntPtr.Zero,ref a,access,out h));return h;}
 static IntPtr Sid(string text){var s=new SecurityIdentifier(text);var b=new byte[s.BinaryLength];s.GetBinaryForm(b,0);var p=Marshal.AllocHGlobal(b.Length);Marshal.Copy(b,0,p,b.Length);return p;}
 public static string[] Read(string text){var h=Open(0x800);var sid=Sid(text);IntPtr p=IntPtr.Zero;try{uint count;uint status=LsaEnumerateAccountRights(h,sid,out p,out count);if(status==0xC0000034)return Array.Empty<string>();Check(status);var r=new string[count];int size=Marshal.SizeOf<US>();for(int i=0;i<count;i++){var u=Marshal.PtrToStructure<US>(IntPtr.Add(p,i*size));r[i]=Marshal.PtrToStringUni(u.Buffer,u.Length/2);}return r;}finally{if(p!=IntPtr.Zero)LsaFreeMemory(p);Marshal.FreeHGlobal(sid);LsaClose(h);}}
 public static void Add(string text){var h=Open(0x810);var sid=Sid(text);string right="SeBatchLogonRight";var p=Marshal.StringToHGlobalUni(right);try{var u=new US{Length=(ushort)(right.Length*2),MaximumLength=(ushort)((right.Length+1)*2),Buffer=p};Check(LsaAddAccountRights(h,sid,new[]{u},1));}finally{Marshal.FreeHGlobal(p);Marshal.FreeHGlobal(sid);LsaClose(h);}}
}
'@
$bakaiAllSids=@($bakaiSid)+@($bakaiGroups.groups)+@('S-1-5-3')
$bakaiDenied=@($bakaiAllSids | Select-Object -Unique | Where-Object { [BakaiBatchRight]::Read($_) -contains 'SeDenyBatchLogonRight' })
if($bakaiDenied.Count){
    @{state='BLOCKED_EXPLICIT_DENY';sids=$bakaiDenied;changed=$false} | ConvertTo-Json | Set-Content (Join-Path $bakaiBoot 'batch-right-receipt.json')
    throw 'Existe proibicao explicita de logon em lote. Nenhuma permissao alterada; diagnostico salvo para revisao.'
}
$bakaiBefore=@([BakaiBatchRight]::Read($bakaiSid))
$bakaiReceipt=@{state='PREPARED';sid=$bakaiSid;before=$bakaiBefore;added=$false;timestamp=(Get-Date).ToUniversalTime().ToString('o')}
$bakaiReceipt | ConvertTo-Json | Set-Content (Join-Path $bakaiBoot 'batch-right-receipt.json')
if($bakaiBefore -notcontains 'SeBatchLogonRight'){[BakaiBatchRight]::Add($bakaiSid);$bakaiReceipt.added=$true}
$bakaiReceipt.after=@([BakaiBatchRight]::Read($bakaiSid))
$bakaiReceipt.state='BATCH_RIGHT_VERIFIED'
$bakaiReceipt | ConvertTo-Json | Set-Content (Join-Path $bakaiBoot 'batch-right-receipt.json')
Write-Host 'Permissao de logon em lote verificada somente para a conta BAKAI. Testando tarefa existente, sem solicitar senha.'
& (Join-Path $PSScriptRoot 'Boot-Diagnostic.ps1')
