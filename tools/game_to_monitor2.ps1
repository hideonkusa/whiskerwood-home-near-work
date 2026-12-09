# Moves the windowed Whiskerwood game so its client area fills the second monitor's work area.
Add-Type @"
using System; using System.Runtime.InteropServices;
public class GW { [StructLayout(LayoutKind.Sequential)] public struct R { public int L,T,Ri,B; } [StructLayout(LayoutKind.Sequential)] public struct PT { public int X,Y; }
[DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out R r);
[DllImport("user32.dll")] public static extern bool GetClientRect(IntPtr h, out R r);
[DllImport("user32.dll")] public static extern bool ClientToScreen(IntPtr h, ref PT p);
[DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
[DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
[DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr a, int x, int y, int cx, int cy, uint f); }
"@
$p = Get-Process Whiskerwood-Win64-Shipping -ErrorAction Stop
$h = $p.MainWindowHandle
[void][GW]::ShowWindow($h, 9)
$w = New-Object GW+R; [void][GW]::GetWindowRect($h, [ref]$w)
$c = New-Object GW+PT; [void][GW]::ClientToScreen($h, [ref]$c)
$offX = $c.X - $w.L; $offY = $c.Y - $w.T
$cr = New-Object GW+R; [void][GW]::GetClientRect($h, [ref]$cr)
$x = 1920 + [int]((1280 - $cr.Ri) / 2) - $offX
[void][GW]::SetWindowPos($h, [IntPtr]::Zero, $x, (0 - $offY), 0, 0, 0x0001 -bor 0x0004)
[void][GW]::SetForegroundWindow($h)
$c2 = New-Object GW+PT; [void][GW]::ClientToScreen($h, [ref]$c2)
"client at $($c2.X),$($c2.Y) size $($cr.Ri)x$($cr.B)"
