using System;
using System.Runtime.InteropServices;
using System.Text;
using System.Windows.Interop;
using System.Windows.Media.Imaging;

namespace ZikitShell
{
    static class Native
    {
        [StructLayout(LayoutKind.Sequential)] public struct RECT { public int L, T, R, B; }
        [StructLayout(LayoutKind.Sequential)] public struct APPBARDATA { public int cbSize; public IntPtr hWnd; public int uCallbackMessage; public int uEdge; public RECT rc; public IntPtr lParam; }
        [StructLayout(LayoutKind.Sequential)] struct SIZE { public int w, h; }
        [StructLayout(LayoutKind.Sequential, Pack = 4)] struct PKEY { public Guid g; public int id; }
        [StructLayout(LayoutKind.Sequential)] struct PROPVARIANT { public short vt; short a, b, c; public IntPtr p; IntPtr q; }
        [StructLayout(LayoutKind.Sequential)] public struct KBD { public int vk, scan, flags, time; public IntPtr extra; }

        public delegate bool EnumProc(IntPtr h, IntPtr l);
        public delegate IntPtr HookProc(int code, IntPtr w, ref KBD l);
        [DllImport("shell32.dll")] public static extern IntPtr SHAppBarMessage(int msg, ref APPBARDATA d);
        [DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern IntPtr FindWindow(string c, string t);
        [DllImport("user32.dll")] public static extern bool ShowWindow(IntPtr h, int c);
        [DllImport("user32.dll")] public static extern bool ShowWindowAsync(IntPtr h, int c);
        [DllImport("user32.dll")] public static extern bool IsWindowVisible(IntPtr h);
        [DllImport("user32.dll")] public static extern bool IsIconic(IntPtr h);
        [DllImport("user32.dll")] public static extern bool EnumWindows(EnumProc p, IntPtr l);
        [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern int GetWindowText(IntPtr h, StringBuilder s, int n);
        [DllImport("user32.dll", CharSet = CharSet.Unicode)] static extern int GetClassName(IntPtr h, StringBuilder s, int n);
        [DllImport("user32.dll")] public static extern IntPtr GetWindow(IntPtr h, int c);
        [DllImport("user32.dll", EntryPoint = "GetWindowLongPtrW")] public static extern IntPtr GetWindowLong(IntPtr h, int i);
        [DllImport("user32.dll", EntryPoint = "SetWindowLongPtrW")] public static extern IntPtr SetWindowLong(IntPtr h, int i, IntPtr v);
        [DllImport("user32.dll")] public static extern IntPtr GetForegroundWindow();
        [DllImport("user32.dll")] public static extern bool SetForegroundWindow(IntPtr h);
        [DllImport("user32.dll")] public static extern int GetWindowThreadProcessId(IntPtr h, out int pid);
        [DllImport("user32.dll")] public static extern IntPtr GetKeyboardLayout(int tid);
        [DllImport("user32.dll")] public static extern bool GetWindowRect(IntPtr h, out RECT r);
        [DllImport("user32.dll")] public static extern bool SetWindowPos(IntPtr h, IntPtr a, int x, int y, int w, int t, int f);
        [DllImport("user32.dll")] public static extern bool PostMessage(IntPtr h, int m, IntPtr w, IntPtr l);
        [DllImport("user32.dll", CharSet = CharSet.Unicode)] public static extern int RegisterWindowMessage(string s);
        [DllImport("user32.dll")] public static extern void keybd_event(byte vk, byte scan, int flags, IntPtr extra);
        [DllImport("user32.dll")] public static extern IntPtr SetWindowsHookEx(int id, HookProc p, IntPtr mod, int tid);
        [DllImport("user32.dll")] public static extern IntPtr CallNextHookEx(IntPtr h, int c, IntPtr w, ref KBD l);
        [DllImport("kernel32.dll", CharSet = CharSet.Unicode)] public static extern IntPtr GetModuleHandle(string n);
        [DllImport("dwmapi.dll")] static extern int DwmGetWindowAttribute(IntPtr h, int a, out int v, int s);
        [DllImport("kernel32.dll")] static extern IntPtr OpenProcess(int a, bool i, int p);
        [DllImport("kernel32.dll")] static extern bool CloseHandle(IntPtr h);
        [DllImport("kernel32.dll", CharSet = CharSet.Unicode)] static extern bool QueryFullProcessImageName(IntPtr h, int f, StringBuilder s, ref int n);
        [DllImport("gdi32.dll")] static extern bool DeleteObject(IntPtr h);
        [DllImport("ole32.dll")] static extern int PropVariantClear(ref PROPVARIANT p);
        [DllImport("shell32.dll")] static extern int SHGetPropertyStoreForWindow(IntPtr h, ref Guid iid, [MarshalAs(UnmanagedType.Interface)] out IPropertyStore s);
        [DllImport("shell32.dll", CharSet = CharSet.Unicode)] static extern int SHCreateItemFromParsingName(string n, IntPtr c, ref Guid iid, [MarshalAs(UnmanagedType.Interface)] out IShellItemImageFactory f);
        [ComImport, Guid("886D8EEB-8CF2-4446-8D02-CDBA1DBDCF99"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
        interface IPropertyStore { void GetCount(out int c); void GetAt(int i, out PKEY k); void GetValue(ref PKEY k, out PROPVARIANT v); }
        [ComImport, Guid("BCC18B79-BA16-442F-80C4-8A59C30C463B"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
        interface IShellItemImageFactory { [PreserveSig] int GetImage(SIZE s, int flags, out IntPtr bmp); }

        public static string Text(IntPtr h) { var s = new StringBuilder(300); GetWindowText(h, s, 300); return s.ToString(); }
        public static string Class(IntPtr h) { var s = new StringBuilder(100); GetClassName(h, s, 100); return s.ToString(); }
        public static string ExeOf(IntPtr h)
        {
            GetWindowThreadProcessId(h, out int pid); IntPtr p = OpenProcess(0x1000, false, pid); if (p == IntPtr.Zero) return null;
            var s = new StringBuilder(600); int n = 600; bool ok = QueryFullProcessImageName(p, 0, s, ref n); CloseHandle(p); return ok ? s.ToString() : null;
        }
        public static string AppIdOf(IntPtr h)
        {
            try
            {
                var iid = typeof(IPropertyStore).GUID; if (SHGetPropertyStoreForWindow(h, ref iid, out var st) != 0) return null;
                var k = new PKEY { g = new Guid("9F4C2855-9F79-4B39-A8D0-E1D42DE1D5F3"), id = 5 }; st.GetValue(ref k, out var v);
                string r = v.vt == 31 ? Marshal.PtrToStringUni(v.p) : null; PropVariantClear(ref v); Marshal.ReleaseComObject(st); return string.IsNullOrEmpty(r) ? null : r;
            }
            catch { return null; }
        }
        /// <summary>Icon of any shell name: a file path or shell:AppsFolder\id.</summary>
        public static BitmapSource Icon(string name, int px)
        {
            try
            {
                var iid = typeof(IShellItemImageFactory).GUID; if (SHCreateItemFromParsingName(name, IntPtr.Zero, ref iid, out var f) != 0) return null;
                int hr = f.GetImage(new SIZE { w = px, h = px }, 0x4, out IntPtr b); Marshal.ReleaseComObject(f); if (hr != 0 || b == IntPtr.Zero) return null;
                try { return FromHBitmap(b); } finally { DeleteObject(b); }
            }
            catch { return null; }
        }
        [StructLayout(LayoutKind.Sequential)] struct BITMAP { public int type, w, h, stride; public short planes, bpp; public IntPtr bits; }
        [DllImport("gdi32.dll")] static extern int GetObject(IntPtr h, int n, out BITMAP b);
        static BitmapSource FromHBitmap(IntPtr hb)
        {
            // CreateBitmapSourceFromHBitmap drops alpha, so copy the 32-bit pixels directly (shell bitmaps are stored bottom-up)
            BitmapSource r; GetObject(hb, Marshal.SizeOf(typeof(BITMAP)), out var b);
            if (b.bpp != 32 || b.bits == IntPtr.Zero) r = Imaging.CreateBitmapSourceFromHBitmap(hb, IntPtr.Zero, System.Windows.Int32Rect.Empty, BitmapSizeOptions.FromEmptyOptions());
            else
            {
                var src = new byte[b.stride * b.h]; Marshal.Copy(b.bits, src, 0, src.Length); var flip = new byte[src.Length];
                for (int y = 0; y < b.h; y++) Buffer.BlockCopy(src, (b.h - 1 - y) * b.stride, flip, y * b.stride, b.stride);
                r = BitmapSource.Create(b.w, b.h, 96, 96, System.Windows.Media.PixelFormats.Pbgra32, null, flip, b.stride);
            }
            r.Freeze(); return r;
        }
        public static bool IsAppWindow(IntPtr h)
        {
            if (!IsWindowVisible(h)) return false; long ex = GetWindowLong(h, -20).ToInt64();
            if ((ex & 0x80) != 0 || (ex & 0x08000000) != 0 && (ex & 0x40000) == 0) return false;
            if (GetWindow(h, 4) != IntPtr.Zero && (ex & 0x40000) == 0) return false;
            if (DwmGetWindowAttribute(h, 14, out int cloaked, 4) == 0 && cloaked != 0) return false;
            string c = Class(h); if (c == "Progman" || c == "WorkerW" || c == "Shell_TrayWnd" || c == "Windows.UI.Core.CoreWindow" || c.StartsWith("HwndWrapper[ZikitShell")) return false;
            return Text(h).Length > 0;
        }
        public static void Keys(params int[] vk)
        {
            foreach (var k in vk) keybd_event((byte)k, 0, k == 0x5B ? 1 : 0, (IntPtr)Mark);
            for (int i = vk.Length - 1; i >= 0; i--) keybd_event((byte)vk[i], 0, (vk[i] == 0x5B ? 1 : 0) | 2, (IntPtr)Mark);
        }
        public const int Mark = 0x5746;   // tags our own keystrokes so the Windows-key hook ignores them
    }
}
