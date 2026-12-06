param(
    [string]$WindowTitle = "AsyncRAT-Win11-Analysis - VMware Workstation",
    [Parameter(Mandatory = $true)]
    [string]$Keys,
    [int]$DelayMs = 700
)

$src = @"
using System;
using System.Text;
using System.Runtime.InteropServices;

public class WinCtl
{
    public delegate bool EnumWindowsProc(IntPtr hWnd, IntPtr lParam);
    [DllImport("user32.dll")] public static extern bool EnumWindows(EnumWindowsProc lpEnumFunc, IntPtr lParam);
    [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowTextW(IntPtr hWnd, StringBuilder lpString, int nMaxCount);
    [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
    [DllImport("user32.dll")] public static extern bool BringWindowToTop(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr hWnd, out uint lpdwProcessId);
    [DllImport("user32.dll")] public static extern bool AttachThreadInput(uint idAttach, uint idAttachTo, bool fAttach);
    [DllImport("kernel32.dll")] public static extern uint GetCurrentThreadId();

    public static IntPtr Found = IntPtr.Zero;

    public static IntPtr FindByTitle(string title)
    {
        Found = IntPtr.Zero;
        EnumWindows((h, l) => {
            if (!IsWindowVisible(h)) return true;
            var sb = new StringBuilder(512);
            GetWindowTextW(h, sb, 512);
            if (sb.ToString() == title) { Found = h; return false; }
            return true;
        }, IntPtr.Zero);
        return Found;
    }

    public static bool ForceFocus(IntPtr hwnd)
    {
        ShowWindow(hwnd, 9);
        uint pid;
        uint targetThread = GetWindowThreadProcessId(hwnd, out pid);
        uint currentThread = GetCurrentThreadId();
        AttachThreadInput(currentThread, targetThread, true);
        BringWindowToTop(hwnd);
        bool ok = SetForegroundWindow(hwnd);
        AttachThreadInput(currentThread, targetThread, false);
        return ok;
    }
}
"@
Add-Type -TypeDefinition $src

# Retry: the window title can be busy/renamed briefly while the guest changes state.
$hwnd = [IntPtr]::Zero
for ($i = 0; $i -lt 20; $i++) {
    $hwnd = [WinCtl]::FindByTitle($WindowTitle)
    if ($hwnd -ne [IntPtr]::Zero) { break }
    Start-Sleep -Milliseconds 250
}
if ($hwnd -eq [IntPtr]::Zero) {
    Write-Output "window not found"
    exit 1
}

[void][WinCtl]::ForceFocus($hwnd)
Start-Sleep -Milliseconds $DelayMs
if ([WinCtl]::GetForegroundWindow() -ne $hwnd) {
    Write-Output "warning: window did not become foreground"
}

$shell = New-Object -ComObject WScript.Shell
$shell.SendKeys($Keys)
Write-Output "sent: $Keys"
