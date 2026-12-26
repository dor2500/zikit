using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Threading;
using System.Web.Script.Serialization;
using System.Windows.Media.Imaging;

namespace ZikitShell
{
    /// <summary>One entry in the dock: something pinned, something running, or both.</summary>
    class App
    {
        public string Id, Name, Exe; public bool Pinned; public List<IntPtr> Windows = new List<IntPtr>(); public BitmapSource Icon;
        public string ShellName => Id.StartsWith("exe:") ? Exe : @"shell:AppsFolder\" + Id;
        public void Launch()
        {
            try { if (Id.StartsWith("exe:")) Process.Start(new ProcessStartInfo(Exe) { UseShellExecute = true }); else Process.Start("explorer.exe", ShellName); } catch { }
        }
    }

    static class Apps
    {
        static readonly string PinFile = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), @"ZikitShell\pins.json");
        static readonly JavaScriptSerializer Js = new JavaScriptSerializer();
        public static List<App> Installed = new List<App>(); public static event Action Loaded;
        static readonly Dictionary<IntPtr, string> idCache = new Dictionary<IntPtr, string>();
        static readonly Dictionary<string, BitmapSource> icons = new Dictionary<string, BitmapSource>();
        static readonly Dictionary<string, string> exeOf = new Dictionary<string, string>();
        static List<string> pins;

        /// <summary>Reads the same list the Start menu shows. Runs once in the background.</summary>
        public static void Load(Action<Action> ui)
        {
            var t = new Thread(() =>
            {
                var l = new List<App>();
                try
                {
                    dynamic sh = Activator.CreateInstance(Type.GetTypeFromProgID("Shell.Application")); dynamic items = sh.NameSpace("shell:AppsFolder").Items(); int n = items.Count;
                    for (int i = 0; i < n; i++) { dynamic it = items.Item(i); string id = it.Path, name = it.Name; if (id.StartsWith("http") || Junk(name) || id == "MSEdge" && !EdgeExists) continue; l.Add(new App { Id = id, Name = name }); }
                }
                catch { }
                l = l.GroupBy(a => a.Name).Select(g => g.First()).OrderBy(a => a.Name, StringComparer.CurrentCulture).ToList();
                ui(() => { Installed = l; Loaded?.Invoke(); });
                foreach (var a in l) { var ic = Native.Icon(a.ShellName, 96); ui(() => a.Icon = Shell.Cfg.AppIcon(a) ?? ic); }
                ui(() => Loaded?.Invoke());
            }) { IsBackground = true };
            t.SetApartmentState(ApartmentState.STA); t.Start();
        }
        static readonly bool EdgeExists = File.Exists(Environment.ExpandEnvironmentVariables(@"%ProgramFiles(x86)%\Microsoft\Edge\Application\msedge.exe"));   // custom builds leave a dead entry behind
        static bool Junk(string n) => n.IndexOf("uninstall", StringComparison.OrdinalIgnoreCase) >= 0 || n.Contains(L.T("הסרת")) || n.EndsWith(".url") || n.IndexOf("readme", StringComparison.OrdinalIgnoreCase) >= 0;

        public static string IdOf(IntPtr h)
        {
            if (idCache.TryGetValue(h, out var id)) return id;
            string exe = Native.ExeOf(h); id = Native.AppIdOf(h);
            if (exe != null && Path.GetFileName(exe).Equals("explorer.exe", StringComparison.OrdinalIgnoreCase)) id = "Microsoft.Windows.Explorer";
            if (id == null && exe != null) id = "exe:" + exe.ToLowerInvariant();
            if (id != null) { idCache[h] = id; if (exe != null) exeOf[id] = exe; }
            return id;
        }

        static List<string> Pins
        {
            get
            {
                if (pins != null) return pins;
                try { pins = Js.Deserialize<List<string>>(File.ReadAllText(PinFile)); } catch { }
                if (pins != null) return pins;
                var p = new List<string> { "Microsoft.Windows.Explorer" };
                string[] want = { "brave", "chrome", "firefox", "msedge", "Microsoft.WindowsStore_", "immersivecontrolpanel", "Microsoft.WindowsTerminal", "WINWORD", "EXCEL", "POWERPNT", "WindowsCalculator", "WindowsNotepad", "Photos_" };
                foreach (var w in want) { var a = Installed.FirstOrDefault(x => x.Id.IndexOf(w, StringComparison.OrdinalIgnoreCase) >= 0); if (a != null && !p.Contains(a.Id) && p.Count < 8) p.Add(a.Id); }
                if (Installed.Count > 0) pins = p;
                return p;
            }
        }
        public static void TogglePin(App a)
        {
            var p = Pins; if (!p.Remove(a.Id)) p.Add(a.Id); pins = p;
            Directory.CreateDirectory(Path.GetDirectoryName(PinFile)); File.WriteAllText(PinFile, Js.Serialize(p));
        }

        /// <summary>Pinned apps first, then whatever else has a window open.</summary>
        public static List<App> Current()
        {
            var r = Pins.Select(p => Make(p, true)).ToList(); var live = new HashSet<IntPtr>();
            Native.EnumWindows((h, l) =>
            {
                if (!Native.IsAppWindow(h)) return true; live.Add(h); string id = IdOf(h); if (id == null) return true;
                var a = r.FirstOrDefault(x => x.Id == id); if (a == null) { a = Make(id, false); r.Add(a); }
                a.Windows.Add(h); return true;
            }, IntPtr.Zero);
            foreach (var k in idCache.Keys.Where(k => !live.Contains(k)).ToList()) idCache.Remove(k);
            return r;
        }
        static App Make(string id, bool pinned)
        {
            var a = new App { Id = id, Pinned = pinned }; var ins = Installed.FirstOrDefault(x => x.Id == id); exeOf.TryGetValue(id, out a.Exe);
            if (id.StartsWith("exe:") && a.Exe == null) a.Exe = id.Substring(4);
            a.Name = ins?.Name ?? (id == "Microsoft.Windows.Explorer" ? L.T("סייר הקבצים") : a.Exe != null ? Describe(a.Exe) : id);
            a.Icon = Shell.Cfg.AppIcon(a); if (a.Icon != null) return a;
            if (!icons.TryGetValue(id, out a.Icon)) { a.Icon = Native.Icon(a.ShellName, 128) ?? (a.Exe != null ? Native.Icon(a.Exe, 128) : null); icons[id] = a.Icon; }
            return a;
        }
        static string Describe(string exe) { try { var d = FileVersionInfo.GetVersionInfo(exe).FileDescription; if (!string.IsNullOrWhiteSpace(d)) return d; } catch { } return Path.GetFileNameWithoutExtension(exe); }

        public static void Activate(App a, IntPtr fg)
        {
            if (a.Windows.Count == 0) { a.Launch(); return; }
            int i = a.Windows.IndexOf(fg);
            if (i >= 0 && a.Windows.Count == 1) { Native.ShowWindowAsync(fg, 6); return; }
            Show(i >= 0 ? a.Windows[a.Windows.Count - 1] : a.Windows[0]);
        }
        public static void Show(IntPtr h) { if (Native.IsIconic(h)) Native.ShowWindowAsync(h, 9); Native.SetForegroundWindow(h); }
    }
}
