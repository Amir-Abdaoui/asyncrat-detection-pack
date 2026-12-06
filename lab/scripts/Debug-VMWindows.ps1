param(
    [string]$WindowTitle = "AsyncRAT-Win11-Analysis - VMware Workstation"
)
Add-Type -AssemblyName System.Windows.Forms

$src = @"
using System;
using System.Text;
using System.Collections.Generic;
using System.Runtime.InteropServices;

public class WinEnum
{
    public delegate bool EnumWindowsProc(IntPtr hWnd, IntPtr lParam);
    [DllImport("user32.dll")] public static extern bool EnumWindows(EnumWindowsProc lpEnumFunc, IntPtr lParam);
    [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern int GetWindowTextW(IntPtr hWnd, StringBuilder lpString, int nMaxCount);
    [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr hWnd);
    [DllImport("user32.dll", CharSet=CharSet.Unicode)] public static extern IntPtr FindWindowW(string lpClassName, string lpWindowName);

    public static List<string> Titles()
    {
        var list = new List<string>();
        EnumWindows((h, l) => {
            if (IsWindowVisible(h)) {
                var sb = new StringBuilder(512);
                GetWindowTextW(h, sb, 512);
                string t = sb.ToString();
                if (t.Length > 0 && (t.Contains("VMware") || t.Contains("AsyncRAT"))) list.Add(t);
            }
            return true;
        }, IntPtr.Zero);
        return list;
    }
}
"@
try { Add-Type -TypeDefinition $src } catch { Write-Output "addtype: $($_.Exception.Message)" }
[WinEnum]::Titles() | ForEach-Object { Write-Output ("TITLE: " + $_) }
Write-Output ("FOUND: " + [WinEnum]::FindWindowW($null, $WindowTitle))
