param(
    [string]$WindowTitle = "AsyncRAT-Win11-Analysis - VMware Workstation",
    [string]$Keys,
    [switch]$Click,
    [double]$ClickXRatio = 0.72,
    [double]$ClickYRatio = 0.55
)

$src = @"
using System;
using System.Text;
using System.Runtime.InteropServices;

public class WinInput
{
    public delegate bool EnumWindowsProc(IntPtr hWnd, IntPtr lParam);
    [DllImport("user32.dll")] public static extern bool EnumWindows(EnumWindowsProc lpEnumFunc, IntPtr lParam);
    [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowTextW(IntPtr hWnd, StringBuilder lpString, int nMaxCount);
    [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
    [DllImport("user32.dll")] public static extern bool BringWindowToTop(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr hWnd, out RECT lpRect);
    [DllImport("user32.dll")] public static extern bool SetCursorPos(int X, int Y);
    [DllImport("user32.dll")] public static extern void mouse_event(uint dwFlags, uint dx, uint dy, uint dwData, UIntPtr dwExtraInfo);
    [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
    [DllImport("user32.dll")] public static extern uint GetWindowThreadProcessId(IntPtr hWnd, out uint lpdwProcessId);
    [DllImport("user32.dll")] public static extern bool AttachThreadInput(uint idAttach, uint idAttachTo, bool fAttach);
    [DllImport("kernel32.dll")] public static extern uint GetCurrentThreadId();

    [StructLayout(LayoutKind.Sequential)]
    public struct RECT { public int Left, Top, Right, Bottom; }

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

    public static bool ClickAt(IntPtr hwnd, double xr, double yr)
    {
        RECT r;
        if (!GetWindowRect(hwnd, out r)) return false;
        int x = r.Left + (int)((r.Right - r.Left) * xr);
        int y = r.Top + (int)((r.Bottom - r.Top) * yr);
        SetCursorPos(x, y);
        mouse_event(0x0002, 0, 0, 0, UIntPtr.Zero);
        mouse_event(0x0004, 0, 0, 0, UIntPtr.Zero);
        return true;
    }
}
"@
Add-Type -TypeDefinition $src

$hwnd = [IntPtr]::Zero
for ($i = 0; $i -lt 20; $i++) {
    $hwnd = [WinInput]::FindByTitle($WindowTitle)
    if ($hwnd -ne [IntPtr]::Zero) { break }
    Start-Sleep -Milliseconds 250
}
if ($hwnd -eq [IntPtr]::Zero) { Write-Output "window not found"; exit 1 }

[void][WinInput]::ForceFocus($hwnd)
Start-Sleep -Milliseconds 600

if ($Click) {
    [void][WinInput]::ClickAt($hwnd, $ClickXRatio, $ClickYRatio)
    Start-Sleep -Milliseconds 900
}

if ($Keys) {
    $shell = New-Object -ComObject WScript.Shell
    $shell.SendKeys($Keys)
    Write-Output "sent: $Keys"
}
