param(
    [Parameter(Mandatory = $true)][string]$Source,
    [Parameter(Mandatory = $true)][string]$Destination,
    [string]$VolumeName = "LABTOOLS"
)

# Build a Joliet ISO from a folder without external tools (IMAPI2).
# Used to move lab tooling into the isolated Windows guest on read-only media.
#
# IMAPI2 hands back an IStream as a raw COM object that Windows PowerShell
# cannot cast directly, so the vtable is called explicitly.

Add-Type -TypeDefinition @"
using System;
using System.Runtime.InteropServices;

public static class ComStream
{
    [UnmanagedFunctionPointer(CallingConvention.StdCall)]
    public delegate int ReadFn(IntPtr self, IntPtr buffer, int count, out int read);

    [UnmanagedFunctionPointer(CallingConvention.StdCall)]
    public delegate int ReleaseFn(IntPtr self);

    public static IntPtr AsIStream(object comObject)
    {
        IntPtr unknown = Marshal.GetIUnknownForObject(comObject);
        Guid iid = new Guid("0000000C-0000-0000-C000-000000000046");
        IntPtr stream;
        int hr = Marshal.QueryInterface(unknown, ref iid, out stream);
        Marshal.Release(unknown);
        if (hr != 0) throw new COMException("QueryInterface(IStream) failed", hr);
        return stream;
    }

    public static ReadFn GetRead(IntPtr stream)
    {
        IntPtr vtable = Marshal.ReadIntPtr(stream);
        IntPtr fn = Marshal.ReadIntPtr(vtable, 3 * IntPtr.Size); // ISequentialStream::Read
        return (ReadFn)Marshal.GetDelegateForFunctionPointer(fn, typeof(ReadFn));
    }

    public static void Release(IntPtr stream)
    {
        IntPtr vtable = Marshal.ReadIntPtr(stream);
        IntPtr fn = Marshal.ReadIntPtr(vtable, 2 * IntPtr.Size); // IUnknown::Release
        ((ReleaseFn)Marshal.GetDelegateForFunctionPointer(fn, typeof(ReleaseFn)))(stream);
    }
}
"@

$sourcePath = (Resolve-Path $Source).Path
$destinationPath = [System.IO.Path]::GetFullPath($Destination)
$parent = Split-Path -Parent $destinationPath
if ($parent -and -not (Test-Path $parent)) { New-Item -ItemType Directory -Force -Path $parent | Out-Null }
if (Test-Path $destinationPath) { Remove-Item $destinationPath -Force }

$fsi = New-Object -ComObject IMAPI2FS.MsftFileSystemImage
$stream = [IntPtr]::Zero
$fileStream = $null
try {
    $fsi.FileSystemsToCreate = 3   # ISO9660 + Joliet
    $fsi.VolumeName = $VolumeName
    $fsi.Root.AddTree($sourcePath, $false)

    $result = $fsi.CreateResultImage()
    $imageStream = $result.ImageStream
    $stream = [ComStream]::AsIStream($imageStream)
    $read = [ComStream]::GetRead($stream)

    $fileStream = [System.IO.File]::Create($destinationPath)
    $buffer = New-Object byte[] 65536
    $handle = [System.Runtime.InteropServices.GCHandle]::Alloc($buffer, [System.Runtime.InteropServices.GCHandleType]::Pinned)
    try {
        while ($true) {
            $count = 0
            $hr = $read.Invoke($stream, $handle.AddrOfPinnedObject(), $buffer.Length, [ref]$count)
            if ($hr -ne 0) { throw ("IStream.Read failed: 0x{0:X8}" -f $hr) }
            if ($count -le 0) { break }
            $fileStream.Write($buffer, 0, $count)
        }
    }
    finally {
        $handle.Free()
    }
}
finally {
    if ($fileStream) { $fileStream.Dispose() }
    if ($stream -ne [IntPtr]::Zero) { [ComStream]::Release($stream) }
    if ($result) { [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($result) }
    [void][System.Runtime.InteropServices.Marshal]::ReleaseComObject($fsi)
}

Get-Item $destinationPath | Select-Object FullName, Length
