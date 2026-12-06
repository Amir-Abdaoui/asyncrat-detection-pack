param(
    [string]$WindowTitle = "AsyncRAT-Win11-Analysis - VMware Workstation",
    [string]$Keys,
    [switch]$Click,
    [double]$ClickXRatio = 0.72,
    [double]$ClickYRatio = 0.55,
    [switch]$Maximize,
    [int]$ResizeWidth = 0,
    [int]$ResizeHeight = 0,
    [int]$DelayMs = 900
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
    [DllImport("user32.dll")] public static extern bool SetProcessDPIAware();
    [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr hWnd);
    [DllImport("user32.dll")] public static extern void SwitchToThisWindow(IntPtr hWnd, bool fAltTab);
    [DllImport("user32.dll")] public static extern void keybd_event(byte bVk, byte bScan, uint dwFlags, UIntPtr dwExtraInfo);
    [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr hWnd, int nCmdShow);
    [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr hWnd, IntPtr after, int x, int y, int cx, int cy, uint flags);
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
        // Raise above other windows, then make it foreground. SetForegroundWindow
        // alone is often refused by the shell when the caller is not foreground.
        SetWindowPos(hwnd, new IntPtr(-1), 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0040); // TOPMOST, NOMOVE, NOSIZE, SHOWWINDOW
        SetWindowPos(hwnd, new IntPtr(-2), 0, 0, 0, 0, 0x0001 | 0x0002 | 0x0040); // NOTOPMOST
        // Simulated ALT grants this process the right to change foreground.
        keybd_event(0x12, 0, 0, UIntPtr.Zero);
        keybd_event(0x12, 0, 2, UIntPtr.Zero);
        SwitchToThisWindow(hwnd, true);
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

[void][WinInput]::SetProcessDPIAware()

$hwnd = [IntPtr]::Zero
for ($i = 0; $i -lt 20; $i++) {
    $hwnd = [WinInput]::FindByTitle($WindowTitle)
    if ($hwnd -ne [IntPtr]::Zero) { break }
    Start-Sleep -Milliseconds 250
}
if ($hwnd -eq [IntPtr]::Zero) { Write-Output "window not found"; exit 1 }

if ($Maximize) {
    [void][WinInput]::ShowWindow($hwnd, 3)
    Start-Sleep -Milliseconds 800
}

if ($ResizeWidth -gt 0 -and $ResizeHeight -gt 0) {
    # SWP_NOZORDER(4) | SWP_SHOWWINDOW(0x40)
    [void][WinInput]::SetWindowPos($hwnd, [IntPtr]::Zero, 10, 10, $ResizeWidth, $ResizeHeight, 0x44)
    Start-Sleep -Milliseconds 800
}

[void][WinInput]::ForceFocus($hwnd)
Start-Sleep -Milliseconds 600
$fg = [WinInput]::GetForegroundWindow()
Write-Output ("foreground match: " + ($fg -eq $hwnd))

if ($Click) {
    [void][WinInput]::ClickAt($hwnd, $ClickXRatio, $ClickYRatio)
    Start-Sleep -Milliseconds $DelayMs
}

if ($Keys) {
    $shell = New-Object -ComObject WScript.Shell
    $shell.SendKeys($Keys)
    Write-Output "sent: $Keys"
}
