using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Threading;
using System.Web.Script.Serialization;
using System.Windows;
using System.Windows.Media;
using System.Windows.Media.Imaging;
using System.Windows.Threading;

namespace ZikitShell
{
    // ---- shell.json, written by engine/Apply.ps1 from themes.json
    class Config
    {
        public string font = "Segoe UI", logo, trash, accent = "#3584e4", wallpaper; public bool dark = true; public Launch launcher = new Launch(); public List<BarCfg> bars = new List<BarCfg>();
        public Dictionary<string, string> icons = new Dictionary<string, string>();
        readonly Dictionary<string, BitmapSource> cache = new Dictionary<string, BitmapSource>();
        /// <summary>A theme may bring its own picture for a few well-known apps (Finder, Settings, Trash).</summary>
        public BitmapSource AppIcon(App a)
        {
            foreach (var k in icons) if (a.Id.IndexOf(k.Key, StringComparison.OrdinalIgnoreCase) >= 0) return Img(k.Value);
            return null;
        }
        public BitmapSource Img(string f)
        {
            if (string.IsNullOrEmpty(f)) return null; if (cache.TryGetValue(f, out var b)) return b;
            try { var i = new BitmapImage(); i.BeginInit(); i.CacheOption = BitmapCacheOption.OnLoad; i.UriSource = new Uri(f); i.EndInit(); i.Freeze(); b = i; } catch { }
            return cache[f] = b;
        }
    }
    class Launch { public string style = "grid", bg = "#E6202020", fg = "#ffffff", panel = "#22ffffff", title = L.T("יישומים"); public double radius = 12; public bool center; public int icon = 72; }
    class BarCfg
    {
        public string edge = "top", bg = "#ff1d1d1d", fg = "#ffffff", border, hover = "#26ffffff", active = "#33ffffff", indicator = "dot", indicatorColor, clock = "HH:mm", font, bg2, tile, startText;
        public double size = 28, icon = 40, radius = 0, gap = 4, margin = 0, fontSize = 13, magnify = 0; public bool dock, glass, reserve = true, bold, labels, outside;
        public string[] left = new string[0], center = new string[0], right = new string[0];
    }

    class Shell : Application
    {
        public static Config Cfg; public static Launcher Menu; public static List<Bar> Bars = new List<Bar>(); public static IntPtr LastForeground; public static bool Rtl;
        static IntPtr hook; static Native.HookProc proc; static bool winDown, combo; static Mutex one;

        [STAThread]
        static void Main(string[] args)
        {
            one = new Mutex(true, "ZikitShell", out bool first); if (!first) return;
            string f = args.Length > 0 ? args[0] : Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.CommonApplicationData), @"Zikit\shell.json");
            if (!File.Exists(f)) return;
            Cfg = new JavaScriptSerializer().Deserialize<Config>(File.ReadAllText(f)); Rtl = System.Globalization.CultureInfo.CurrentUICulture.TextInfo.IsRightToLeft;
            new Shell().Run();
        }
        protected override void OnStartup(StartupEventArgs e)
        {
            ShutdownMode = ShutdownMode.OnExplicitShutdown; DispatcherUnhandledException += (s, x) => { Log(x.Exception); x.Handled = true; };
            for (int i = 0; i < 60 && Native.FindWindow("Shell_TrayWnd", null) == IntPtr.Zero; i++) Thread.Sleep(500);
            if (Cfg.wallpaper == null) Cfg.wallpaper = (string)Microsoft.Win32.Registry.GetValue(@"HKEY_CURRENT_USER\Control Panel\Desktop", "Wallpaper", null);
            HideTaskbar(true); Menu = new Launcher(); foreach (var b in Cfg.bars) { var w = new Bar(b); Bars.Add(w); w.Show(); }
            Apps.Load(a => Dispatcher.BeginInvoke(DispatcherPriority.Background, a)); Apps.Loaded += () => { foreach (var b in Bars) b.Refresh(true); };
            proc = Hook; hook = Native.SetWindowsHookEx(13, proc, Native.GetModuleHandle(null), 0);
            var t = new DispatcherTimer { Interval = TimeSpan.FromMilliseconds(400) }; int n = 0;
            t.Tick += (s, x) =>
            {
                var fg = Native.GetForegroundWindow(); if (Native.IsAppWindow(fg)) LastForeground = fg; else if (Native.Class(fg) is "Progman" or "WorkerW") LastForeground = IntPtr.Zero;
                bool full = IsFullScreen(fg); foreach (var b in Bars) { b.Visibility = full ? Visibility.Hidden : Visibility.Visible; if (!full) b.Refresh(false); }
                if (++n % 3 == 0) HideTaskbar(false);
            };
            t.Start(); SessionEnding += (s, x) => ShowTaskbar();
        }
        static void Log(Exception x) { try { File.AppendAllText(Path.Combine(Path.GetTempPath(), "ZikitShell.log"), DateTime.Now + " " + x + "\r\n"); } catch { } }

        // ---- the real taskbar stays alive (Start, notifications and quick settings need it) but out of sight
        static void HideTaskbar(bool first)
        {
            var h = Native.FindWindow("Shell_TrayWnd", null); if (h == IntPtr.Zero) return;
            var d = new Native.APPBARDATA { cbSize = Marshal.SizeOf(typeof(Native.APPBARDATA)), hWnd = h };
            if ((Native.SHAppBarMessage(4, ref d).ToInt64() & 1) == 0) { d.lParam = (IntPtr)1; Native.SHAppBarMessage(10, ref d); }
            if (Native.IsWindowVisible(h)) Native.ShowWindow(h, 0);
        }
        public static void ShowTaskbar()
        {
            var h = Native.FindWindow("Shell_TrayWnd", null); var d = new Native.APPBARDATA { cbSize = Marshal.SizeOf(typeof(Native.APPBARDATA)), hWnd = h, lParam = (IntPtr)2 };
            Native.SHAppBarMessage(10, ref d); Native.ShowWindow(h, 5);
        }
        static bool IsFullScreen(IntPtr h)
        {
            if (!Native.IsAppWindow(h) || !Native.GetWindowRect(h, out var r)) return false; var b = System.Windows.Forms.Screen.PrimaryScreen.Bounds;
            bool caption = (Native.GetWindowLong(h, -16).ToInt64() & 0xC00000) == 0xC00000; return !caption && r.L <= b.Left && r.T <= b.Top && r.R >= b.Right && r.B >= b.Bottom;
        }

        // ---- the Windows key alone opens the theme's own menu; Win+E and friends keep working
        static IntPtr Hook(int code, IntPtr w, ref Native.KBD k)
        {
            if (code >= 0 && k.extra.ToInt64() != Native.Mark)
            {
                bool down = (int)w == 0x100 || (int)w == 0x104;
                if (k.vk == 0x5B || k.vk == 0x5C)
                {
                    if (down) { if (!winDown) combo = false; winDown = true; }
                    else { winDown = false; if (!combo) { Native.Keys(0xE8); Current.Dispatcher.BeginInvoke(new Action(() => Menu.Toggle())); } }
                }
                else if (down) combo = true;
            }
            return Native.CallNextHookEx(hook, code, w, ref k);
        }
        public static Brush B(string c) { if (string.IsNullOrEmpty(c)) return Brushes.Transparent; var b = (Brush)new BrushConverter().ConvertFromString(c); b.Freeze(); return b; }
        public static Color C(string c) => (Color)ColorConverter.ConvertFromString(c);
    }
}
