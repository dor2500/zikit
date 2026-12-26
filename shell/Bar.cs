using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.Linq;
using System.Runtime.InteropServices;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Controls.Primitives;
using System.Windows.Input;
using System.Windows.Interop;
using System.Windows.Media;
using System.Windows.Media.Animation;
using System.Windows.Media.Effects;
using System.Windows.Media.Imaging;
using System.Windows.Shapes;

namespace ZikitShell
{
    /// <summary>One panel or dock on a screen edge, reserved the same way the real taskbar reserves its space.</summary>
    class Bar : Window
    {
        readonly BarCfg c; readonly bool vert; readonly string edge; readonly DockPanel root = new DockPanel { LastChildFill = false }; readonly Border plate = new Border(); readonly Grid host = new Grid();
        readonly List<Action> ticks = new List<Action>(); StackPanel taskPanel; string taskState = ""; double scale = 1; IntPtr hwnd; readonly int msgTaskbar = Native.RegisterWindowMessage("TaskbarCreated"), msgBar = Native.RegisterWindowMessage("ZikitShellBar"); bool registered;
        static readonly FontFamily Glyphs = new FontFamily("Segoe Fluent Icons, Segoe MDL2 Assets");

        public Bar(BarCfg cfg)
        {
            c = cfg; edge = Shell.Rtl && cfg.edge == "left" ? "right" : Shell.Rtl && cfg.edge == "right" ? "left" : cfg.edge; vert = edge == "left" || edge == "right";
            Title = "ZikitShell"; WindowStyle = WindowStyle.None; ResizeMode = ResizeMode.NoResize; ShowInTaskbar = false; Topmost = true; AllowsTransparency = true; Background = Brushes.Transparent; ShowActivated = false; UseLayoutRounding = true;
            FlowDirection = Shell.Rtl ? FlowDirection.RightToLeft : FlowDirection.LeftToRight; FontFamily = new FontFamily(c.font ?? Shell.Cfg.font); FontSize = c.fontSize; Foreground = Shell.B(c.fg); if (c.bold) FontWeight = FontWeights.SemiBold;
            plate.CornerRadius = new CornerRadius(c.radius); plate.Background = Paint(); if (c.border != null) { plate.BorderBrush = Shell.B(c.border); plate.BorderThickness = c.radius > 0 ? new Thickness(1) : edge == "top" ? new Thickness(0, 0, 0, 1) : edge == "bottom" ? new Thickness(0, 1, 0, 0) : new Thickness(0); }
            Build(); Content = host; SourceInitialized += OnInit; Closed += (s, e) => Unreserve();
        }
        Brush Paint()
        {
            if (c.bg2 == null) return Shell.B(c.bg);
            var g = new LinearGradientBrush(Shell.C(c.bg), Shell.C(c.bg2), vert ? 0 : 90); g.Freeze(); return g;
        }

        // ------------------------------------------------------------ layout
        void Build()
        {
            var a = Zone(c.left); var m = Zone(c.center); var z = Zone(c.right);
            if (c.dock)
            {
                // a dock is one floating plate in the middle of the edge
                var all = new StackPanel { Orientation = vert ? Orientation.Vertical : Orientation.Horizontal }; foreach (var p in new[] { a, m, z }) all.Children.Add(p);
                double pad = c.gap + 2; var g = new Grid { HorizontalAlignment = vert ? H(edge) : HorizontalAlignment.Center, VerticalAlignment = vert ? VerticalAlignment.Center : V(edge) };
                g.Margin = edge == "bottom" ? new Thickness(0, 0, 0, c.margin) : edge == "top" ? new Thickness(0, c.margin, 0, 0) : new Thickness(c.margin, 0, c.margin, 0);
                if (vert) { plate.Width = c.icon + 2 * pad; plate.HorizontalAlignment = H(edge); } else { plate.Height = c.icon + 2 * pad; plate.VerticalAlignment = V(edge); }
                if (c.glass) AddGlass(g); g.Children.Add(plate); all.Margin = new Thickness(pad); if (vert) all.HorizontalAlignment = H(edge); else all.VerticalAlignment = V(edge); g.Children.Add(all); host.Children.Add(g);
                plate.Effect = new DropShadowEffect { BlurRadius = 14, ShadowDepth = 2, Direction = 270, Opacity = .35 };
                if (c.magnify > 0) { all.MouseMove += (s, e) => Magnify(e); all.MouseLeave += (s, e) => Magnify(null); }
                return;
            }
            if (c.glass) AddGlass(host); host.Children.Add(plate);
            DockPanel.SetDock(a, vert ? Dock.Top : Dock.Left); DockPanel.SetDock(z, vert ? Dock.Bottom : Dock.Right); root.Children.Add(a); root.Children.Add(z); host.Children.Add(root);
            m.HorizontalAlignment = HorizontalAlignment.Center; m.VerticalAlignment = VerticalAlignment.Center; host.Children.Add(m);
            if (c.margin > 0) host.Margin = new Thickness(c.margin);
        }
        static HorizontalAlignment H(string e) => (e == "left") != Shell.Rtl ? HorizontalAlignment.Left : HorizontalAlignment.Right;
        static VerticalAlignment V(string e) => e == "top" ? VerticalAlignment.Top : VerticalAlignment.Bottom;

        /// <summary>Glass without blurring live windows: the wallpaper behind the bar, blurred once.</summary>
        void AddGlass(Grid g)
        {
            var img = Shell.Cfg.Img(Shell.Cfg.wallpaper); if (img == null) return;
            var r = new Rectangle { IsHitTestVisible = false, RadiusX = c.radius, RadiusY = c.radius };
            if (c.dock) { if (vert) { r.Width = c.icon + 2 * (c.gap + 2); r.HorizontalAlignment = H(edge); } else { r.Height = c.icon + 2 * (c.gap + 2); r.VerticalAlignment = V(edge); } }
            g.Children.Add(r);
            r.SizeChanged += (s, e) =>
            {
                if (r.ActualWidth < 2 || r.ActualHeight < 2) return; double sw = SystemParameters.PrimaryScreenWidth, sh = SystemParameters.PrimaryScreenHeight;
                double k = Math.Max(sw / img.PixelWidth, sh / img.PixelHeight), ox = (sw - img.PixelWidth * k) / 2, oy = (sh - img.PixelHeight * k) / 2;
                double x = vert ? (edge == "left" ? 0 : sw - r.ActualWidth) : (sw - r.ActualWidth) / 2, y = vert ? (sh - r.ActualHeight) / 2 : edge == "top" ? 0 : sh - r.ActualHeight - c.margin;
                var small = new RenderTargetBitmap(Math.Max(1, (int)(r.ActualWidth / 4)), Math.Max(1, (int)(r.ActualHeight / 4)), 96, 96, PixelFormats.Pbgra32); var v = new DrawingVisual { Effect = new BlurEffect { Radius = 9 } };
                using (var d = v.RenderOpen()) d.DrawImage(img, new Rect((ox - x) / 4, (oy - y) / 4, img.PixelWidth * k / 4, img.PixelHeight * k / 4));
                small.Render(v); small.Freeze(); r.Fill = new ImageBrush(small) { Stretch = Stretch.Fill, RelativeTransform = Shell.Rtl ? new ScaleTransform(-1, 1, .5, .5) : null };
            };
        }

        // ------------------------------------------------------------ window and reserved space
        void OnInit(object s, EventArgs e)
        {
            var src = (HwndSource)PresentationSource.FromVisual(this); hwnd = src.Handle; scale = src.CompositionTarget.TransformToDevice.M11; src.AddHook(Wnd);
            Native.SetWindowLong(hwnd, -20, (IntPtr)(Native.GetWindowLong(hwnd, -20).ToInt64() | 0x08000080)); Place();
        }
        IntPtr Wnd(IntPtr h, int m, IntPtr w, IntPtr l, ref bool done)
        {
            if (m == msgTaskbar) { registered = false; Dispatcher.BeginInvoke(new Action(Place)); }
            else if (m == msgBar && (int)w == 1 || m == 0x7E) Dispatcher.BeginInvoke(new Action(Place));
            return IntPtr.Zero;
        }
        double Thick => c.dock ? c.icon + 2 * (c.gap + 2) + c.margin : c.size;
        void Place()
        {
            var b = System.Windows.Forms.Screen.PrimaryScreen.Bounds; int t = (int)Math.Round(Thick * scale); int e = edge == "left" ? 0 : edge == "top" ? 1 : edge == "right" ? 2 : 3;
            var d = new Native.APPBARDATA { cbSize = Marshal.SizeOf(typeof(Native.APPBARDATA)), hWnd = hwnd, uCallbackMessage = msgBar, uEdge = e, rc = new Native.RECT { L = b.Left, T = b.Top, R = b.Right, B = b.Bottom } };
            if (c.reserve)
            {
                if (!registered) { Native.SHAppBarMessage(0, ref d); registered = true; }
                Native.SHAppBarMessage(2, ref d); Cut(ref d.rc, e, t); Native.SHAppBarMessage(3, ref d);
            }
            else Cut(ref d.rc, e, t);
            // magnified icons and tooltips need headroom; that part of the window is empty and lets clicks through
            int extra = c.dock ? (int)((c.icon * c.magnify + 26) * scale) : 0; var r = d.rc; if (e == 0) r.R += extra; if (e == 1) r.B += extra; if (e == 2) r.L -= extra; if (e == 3) r.T -= extra;
            Native.SetWindowPos(hwnd, (IntPtr)(-1), r.L, r.T, r.R - r.L, r.B - r.T, 0x10);
        }
        static void Cut(ref Native.RECT r, int e, int t) { if (e == 0) r.R = r.L + t; else if (e == 1) r.B = r.T + t; else if (e == 2) r.L = r.R - t; else r.T = r.B - t; }
        void Unreserve() { if (!registered) return; var d = new Native.APPBARDATA { cbSize = Marshal.SizeOf(typeof(Native.APPBARDATA)), hWnd = hwnd }; Native.SHAppBarMessage(1, ref d); }

        // ------------------------------------------------------------ items
        StackPanel Zone(string[] items)
        {
            var p = new StackPanel { Orientation = vert ? Orientation.Vertical : Orientation.Horizontal }; foreach (var i in items) foreach (var u in Item(i)) p.Children.Add(u); return p;
        }
        IEnumerable<UIElement> Item(string id)
        {
            switch (id)
            {
                case "logo": yield return Btn(Pic(Shell.Cfg.Img(Shell.Cfg.logo), c.dock ? c.icon : Math.Min(c.size * .62, 30)), L.T("תפריט המערכת"), b => SystemMenu(b)); break;
                case "start": { var s = new StackPanel { Orientation = Orientation.Horizontal }; s.Children.Add(Pic(Shell.Cfg.Img(Shell.Cfg.logo), Math.Min(c.size * .66, 32))); if (c.startText != null) s.Children.Add(new TextBlock { Text = c.startText, Margin = new Thickness(6, 0, 2, 0), VerticalAlignment = VerticalAlignment.Center }); yield return Btn(s, L.T("תפריט יישומים"), b => Shell.Menu.Toggle(this, b)); break; }
                case "activities": yield return Btn(new TextBlock { Text = L.T("פעילויות") }, L.T("סקירת חלונות"), b => Native.Keys(0x5B, 0x09)); break;
                case "apps": yield return DockIcon(AppsGrid(), L.T("הצגת יישומים"), b => Shell.Menu.Toggle(this, b)); break;
                case "launchpad": yield return Btn(new TextBlock { Text = L.T("יישומים") }, null, b => Shell.Menu.Toggle(this, b)); break;
                case "appname": { var t = new TextBlock { FontWeight = FontWeights.Bold }; ticks.Add(() => t.Text = ActiveName()); yield return Pad(t); break; }
                case "menus": foreach (var u in Menus()) yield return u; break;
                case "clock": { var t = new TextBlock { TextAlignment = TextAlignment.Center }; ticks.Add(() => t.Text = string.Join("\n", c.clock.Split('|').Select(f => DateTime.Now.ToString(f, CultureInfo.CurrentCulture)))); yield return Btn(t, null, b => Native.Keys(0x5B, 0x4E)); break; }
                case "status": yield return Status(); break;
                case "lang": { var t = new TextBlock(); ticks.Add(() => t.Text = Lang()); yield return Btn(t, L.T("החלפת שפה"), b => { if (Shell.LastForeground != IntPtr.Zero) Native.SetForegroundWindow(Shell.LastForeground); Native.Keys(0x5B, 0x20); }); break; }
                case "power": yield return Btn(Glyph(""), L.T("כיבוי"), b => PowerMenu(b)); break;
                case "search": yield return Btn(Glyph(""), L.T("חיפוש"), b => Shell.Menu.Toggle(this, b)); break;
                case "trash": yield return DockIcon(Pic(Shell.Cfg.Img(Shell.Cfg.trash) ?? Native.Icon("shell:RecycleBinFolder", 128), c.icon), L.T("סל המיחזור"), b => Open("explorer.exe", "shell:RecycleBinFolder")); break;
                case "sep": yield return new Rectangle { Fill = Shell.B(c.fg), Opacity = .25, Width = vert ? c.icon * .8 : 1, Height = vert ? 1 : c.dock ? c.icon * .8 : c.size * .5, Margin = vert ? new Thickness(0, 6, 0, 6) : new Thickness(6, 0, 6, 0), VerticalAlignment = VerticalAlignment.Center, HorizontalAlignment = HorizontalAlignment.Center }; break;
                case "tasks": taskPanel = new StackPanel { Orientation = vert ? Orientation.Vertical : Orientation.Horizontal, VerticalAlignment = c.dock && !vert ? V(edge) : VerticalAlignment.Stretch }; yield return taskPanel; break;
                case "desktop": yield return Btn(Glyph(""), L.T("הצגת שולחן העבודה"), b => Native.Keys(0x5B, 0x44)); break;
            }
        }
        FrameworkElement Pic(ImageSource i, double s) { var m = new Image { Source = i, Width = s, Height = s, VerticalAlignment = VerticalAlignment.Center, FlowDirection = FlowDirection.LeftToRight }; RenderOptions.SetBitmapScalingMode(m, BitmapScalingMode.HighQuality); return m; }
        TextBlock Glyph(string g) => new TextBlock { Text = g, FontFamily = Glyphs, FontSize = Math.Min(c.fontSize + 2, c.size * .5), FontWeight = FontWeights.Normal, VerticalAlignment = VerticalAlignment.Center };
        FrameworkElement Pad(FrameworkElement e) { e.VerticalAlignment = VerticalAlignment.Center; e.Margin = new Thickness(8, 0, 8, 0); return e; }
        FrameworkElement AppsGrid()
        {
            var own = Shell.Cfg.icons.TryGetValue("@apps", out var f) ? Shell.Cfg.Img(f) : null; if (own != null) return Pic(own, c.icon);
            var g = new UniformGrid { Rows = 3, Columns = 3, Width = c.icon * .5, Height = c.icon * .5 }; for (int i = 0; i < 9; i++) g.Children.Add(new Ellipse { Fill = Shell.B(c.fg), Margin = new Thickness(c.icon * .03) }); return new Grid { Width = c.icon, Height = c.icon, Background = Brushes.Transparent, Children = { g } };
        }
        /// <summary>A flat panel button: hover tint, no focus, click runs an action.</summary>
        Border Btn(FrameworkElement inner, string tip, Action<FrameworkElement> click)
        {
            inner.VerticalAlignment = VerticalAlignment.Center; inner.HorizontalAlignment = HorizontalAlignment.Center;
            var b = new Border { Child = inner, Padding = vert ? new Thickness(0, 6, 0, 6) : new Thickness(8, 0, 8, 0), Background = Brushes.Transparent, CornerRadius = new CornerRadius(c.radius > 0 || c.size < 34 ? 6 : 4), ToolTip = tip, Margin = new Thickness(0, c.size > 34 ? 4 : 2, 0, c.size > 34 ? 4 : 2) };
            b.MouseEnter += (s, e) => b.Background = Shell.B(c.hover); b.MouseLeave += (s, e) => b.Background = Brushes.Transparent; b.MouseLeftButtonUp += (s, e) => { click(b); e.Handled = true; }; return b;
        }

        // ------------------------------------------------------------ dock icons
        FrameworkElement DockIcon(FrameworkElement pic, string tip, Action<FrameworkElement> click, App a = null, bool active = false)
        {
            var body = new Grid { Width = c.icon, Height = c.icon, Children = { pic } }; pic.HorizontalAlignment = HorizontalAlignment.Center; pic.VerticalAlignment = VerticalAlignment.Center;
            var holder = new Border { Child = body, Background = active ? Shell.B(c.active) : Brushes.Transparent, CornerRadius = new CornerRadius(Math.Min(10, c.icon * .2)), Padding = new Thickness(c.dock ? 0 : 4), LayoutTransform = new ScaleTransform(1, 1) };
            if (c.tile != null) { body.Background = Brushes.Transparent; holder.Background = Shell.B(active ? c.active : c.tile); holder.Padding = new Thickness(3); body.Width = body.Height = c.icon - 6; if (pic is Image im) im.Width = im.Height = c.icon - 10; }
            if (c.labels && a != null)
            {
                var row = new StackPanel { Orientation = Orientation.Horizontal }; holder.Child = null; row.Children.Add(body); row.Children.Add(new TextBlock { Text = a.Windows.Count > 0 ? Native.Text(a.Windows[0]) : a.Name, MaxWidth = 150, TextTrimming = TextTrimming.CharacterEllipsis, VerticalAlignment = VerticalAlignment.Center, Margin = new Thickness(6, 0, 6, 0) }); if (a.Windows.Count > 0) holder.Child = row; else { row.Children.Clear(); holder.Child = body; }
            }
            var g = new Grid { Margin = vert ? new Thickness(0, c.gap / 2, 0, c.gap / 2) : new Thickness(c.gap / 2, 0, c.gap / 2, 0), Background = Brushes.Transparent, Children = { holder }, Tag = holder, VerticalAlignment = c.dock && !vert ? V(edge) : VerticalAlignment.Center };
            if (a != null && a.Windows.Count > 0 && Mark(a.Windows.Count, active) is FrameworkElement k) g.Children.Add(k);
            ToolTipService.SetInitialShowDelay(g, 250); g.ToolTip = new ToolTip { Content = tip, Placement = edge == "bottom" ? PlacementMode.Top : edge == "top" ? PlacementMode.Bottom : edge == "left" ? PlacementMode.Right : PlacementMode.Left, FontFamily = FontFamily };
            if (c.magnify <= 0) { g.MouseEnter += (s, e) => { if (!active && c.tile == null) holder.Background = Shell.B(c.hover); }; g.MouseLeave += (s, e) => { if (!active && c.tile == null) holder.Background = Brushes.Transparent; }; }
            g.MouseLeftButtonUp += (s, e) => { if (a != null && a.Windows.Count == 0) Bounce(g); click(g); e.Handled = true; }; return g;
        }
        FrameworkElement Mark(int n, bool active)
        {
            if (c.indicator == "none") return null; var col = Shell.B(c.indicatorColor ?? c.fg); var p = new StackPanel { Orientation = vert ? Orientation.Vertical : Orientation.Horizontal, IsHitTestVisible = false };
            bool line = c.indicator == "line"; int k = line ? 1 : Math.Min(n, 3); double z = 4;
            for (int i = 0; i < k; i++) p.Children.Add(new Rectangle { Fill = col, RadiusX = 2, RadiusY = 2, Width = line && !vert ? (active ? c.icon * .6 : c.icon * .25) : vert && line ? 3 : z, Height = line && vert ? (active ? c.icon * .6 : c.icon * .25) : line ? 3 : z, Margin = new Thickness(1) });
            double o = c.dock ? -(c.gap + 1) : c.outside ? -5 : -2;
            if (vert) { p.VerticalAlignment = VerticalAlignment.Center; p.HorizontalAlignment = H(edge); o = c.dock ? o : 1; p.Margin = H(edge) == HorizontalAlignment.Right ? new Thickness(0, 0, o, 0) : new Thickness(o, 0, 0, 0); }
            else { p.HorizontalAlignment = HorizontalAlignment.Center; p.VerticalAlignment = edge == "top" ? VerticalAlignment.Top : VerticalAlignment.Bottom; p.Margin = edge == "top" ? new Thickness(0, o, 0, 0) : new Thickness(0, 0, 0, o); }
            return p;
        }
        static void Bounce(FrameworkElement g) { var t = new TranslateTransform(); g.RenderTransform = t; t.BeginAnimation(TranslateTransform.YProperty, new DoubleAnimation(0, -18, TimeSpan.FromMilliseconds(260)) { AutoReverse = true, RepeatBehavior = new RepeatBehavior(3), EasingFunction = new QuadraticEase() }); }
        void Magnify(MouseEventArgs e)
        {
            foreach (var g in AllDockIcons())
            {
                double k = 1; if (e != null) { var p = e.GetPosition(g); double d = Math.Abs((vert ? p.Y - g.ActualHeight / 2 : p.X - g.ActualWidth / 2)) / (c.icon * 2.2); if (d < 1) k = 1 + c.magnify * (Math.Cos(d * Math.PI) + 1) / 2; }
                var t = (ScaleTransform)((Border)g.Tag).LayoutTransform; if (e == null) { var an = new DoubleAnimation(1, TimeSpan.FromMilliseconds(140)); t.BeginAnimation(ScaleTransform.ScaleXProperty, an); t.BeginAnimation(ScaleTransform.ScaleYProperty, an); } else { t.BeginAnimation(ScaleTransform.ScaleXProperty, null); t.BeginAnimation(ScaleTransform.ScaleYProperty, null); t.ScaleX = t.ScaleY = k; }
            }
        }
        IEnumerable<Grid> AllDockIcons() => Walk(host).OfType<Grid>().Where(g => g.Tag is Border);
        static IEnumerable<DependencyObject> Walk(DependencyObject o) { for (int i = 0; i < VisualTreeHelper.GetChildrenCount(o); i++) { var ch = VisualTreeHelper.GetChild(o, i); yield return ch; foreach (var x in Walk(ch)) yield return x; } }

        public void Refresh(bool force)
        {
            foreach (var t in ticks) t(); if (taskPanel == null) return;
            var l = Apps.Current(); var fg = Shell.LastForeground; string st = string.Join("|", l.Select(a => a.Id + a.Windows.Count + a.Windows.Contains(fg) + (a.Icon != null) + (c.labels && a.Windows.Count > 0 ? Native.Text(a.Windows[0]) : "")));
            if (st == taskState && !force) return; if (taskPanel.IsMouseOver && c.magnify > 0 && !force) return; taskState = st; taskPanel.Children.Clear();
            foreach (var a in l) { var app = a; var u = DockIcon(Pic(a.Icon, c.dock || c.labels ? c.icon : c.icon - 4), a.Name, b => Apps.Activate(app, Shell.LastForeground), a, a.Windows.Contains(fg) && c.magnify <= 0); u.MouseRightButtonUp += (s, e) => { AppMenu(u, app); e.Handled = true; }; taskPanel.Children.Add(u); }
        }

        // ------------------------------------------------------------ menus
        ContextMenu NewMenu(FrameworkElement at)
        {
            var bg = Shell.Cfg.dark ? "#ff2b2b2b" : "#fff6f6f6"; var fg = Shell.Cfg.dark ? "#ffffff" : "#1d1d1f";
            var m = new ContextMenu { PlacementTarget = at, Placement = edge == "bottom" ? PlacementMode.Top : edge == "top" ? PlacementMode.Bottom : edge == "left" ? PlacementMode.Right : PlacementMode.Left, FlowDirection = FlowDirection, FontFamily = FontFamily, FontSize = 13, Style = MenuStyle(bg, fg) }; return m;
        }
        static Style MenuStyle(string bg, string fg)
        {
            string x = $@"<Style xmlns='http://schemas.microsoft.com/winfx/2006/xaml/presentation' xmlns:x='http://schemas.microsoft.com/winfx/2006/xaml' TargetType='ContextMenu'>
<Style.Resources>
<Style TargetType='MenuItem'><Setter Property='Foreground' Value='{fg}'/><Setter Property='Template'><Setter.Value><ControlTemplate TargetType='MenuItem'>
<Border x:Name='b' CornerRadius='5' Padding='10,5,18,5' Background='Transparent'><ContentPresenter ContentSource='Header'/></Border>
<ControlTemplate.Triggers><Trigger Property='IsHighlighted' Value='True'><Setter TargetName='b' Property='Background' Value='{Shell.Cfg.accent}'/><Setter Property='Foreground' Value='White'/></Trigger><Trigger Property='IsEnabled' Value='False'><Setter Property='Opacity' Value='0.5'/></Trigger></ControlTemplate.Triggers>
</ControlTemplate></Setter.Value></Setter></Style>
<Style x:Key='{{x:Static MenuItem.SeparatorStyleKey}}' TargetType='Separator'><Setter Property='Template'><Setter.Value><ControlTemplate TargetType='Separator'><Rectangle Height='1' Margin='8,4' Fill='{fg}' Opacity='0.18'/></ControlTemplate></Setter.Value></Setter></Style>
</Style.Resources>
<Setter Property='Template'><Setter.Value><ControlTemplate TargetType='ContextMenu'><Border Margin='8' Padding='5' CornerRadius='10' Background='{bg}' BorderBrush='#33808080' BorderThickness='1'><Border.Effect><DropShadowEffect BlurRadius='12' ShadowDepth='2' Opacity='.35'/></Border.Effect><ItemsPresenter/></Border></ControlTemplate></Setter.Value></Setter>
<Setter Property='HasDropShadow' Value='True'/></Style>";
            return (Style)System.Windows.Markup.XamlReader.Parse(x);
        }
        static void Add(ContextMenu m, string t, Action a) { if (t == "-") { m.Items.Add(new Separator()); return; } var i = new MenuItem { Header = t, IsEnabled = a != null }; if (a != null) i.Click += (s, e) => a(); m.Items.Add(i); }
        public static void Open(string f, string a = "") { try { Process.Start(new ProcessStartInfo(f, a) { UseShellExecute = true }); } catch { } }

        void AppMenu(FrameworkElement at, App a)
        {
            var m = NewMenu(at); foreach (var w in a.Windows) { var h = w; Add(m, Short(Native.Text(h)), () => Apps.Show(h)); } if (a.Windows.Count > 0) Add(m, "-", null);
            Add(m, a.Windows.Count > 0 ? L.T("חלון חדש") : L.T("פתיחה"), a.Launch); Add(m, a.Pinned ? L.T("הסרה מהסרגל") : L.T("שמירה בסרגל"), () => { Apps.TogglePin(a); foreach (var b in Shell.Bars) b.Refresh(true); });
            if (a.Windows.Count > 0) { Add(m, "-", null); Add(m, a.Windows.Count > 1 ? L.T("סגירת כל החלונות") : L.T("סגירה"), () => { foreach (var h in a.Windows) Native.PostMessage(h, 0x10, IntPtr.Zero, IntPtr.Zero); }); } m.IsOpen = true;
        }
        static string Short(string s) => (s.Length > 46 ? s.Substring(0, 45) + "…" : s).Replace("_", "__");
        void SystemMenu(FrameworkElement at)
        {
            var m = NewMenu(at); Add(m, L.T("אודות המחשב"), () => Open("ms-settings:about")); Add(m, "-", null); Add(m, L.T("הגדרות המערכת…"), () => Open("ms-settings:")); Add(m, L.T("חנות היישומים…"), () => Open("ms-windows-store:")); Add(m, L.T("מנהל המשימות"), () => Open("taskmgr.exe")); Add(m, "-", null); AddPower(m); m.IsOpen = true;
        }
        void PowerMenu(FrameworkElement at) { var m = NewMenu(at); AddPower(m); m.IsOpen = true; }
        public static void AddPower(ContextMenu m)
        {
            Add(m, L.T("שינה"), () => System.Windows.Forms.Application.SetSuspendState(System.Windows.Forms.PowerState.Suspend, false, false)); Add(m, L.T("הפעלה מחדש…"), () => Confirm(L.T("להפעיל מחדש את המחשב?"), "/r /t 0")); Add(m, L.T("כיבוי…"), () => Confirm(L.T("לכבות את המחשב?"), "/s /t 0")); Add(m, "-", null);
            Add(m, L.T("נעילת המסך"), () => Open("rundll32.exe", "user32.dll,LockWorkStation")); Add(m, L.T("התנתקות…"), () => Confirm(L.T("להתנתק מהחשבון?"), "/l"));
        }
        static void Confirm(string q, string args) { if (MessageBox.Show(q, "Zikit", MessageBoxButton.YesNo, MessageBoxImage.Question, MessageBoxResult.No, Shell.Rtl ? MessageBoxOptions.RtlReading | MessageBoxOptions.RightAlign : 0) == MessageBoxResult.Yes) Process.Start(new ProcessStartInfo("shutdown.exe", args) { CreateNoWindow = true, UseShellExecute = false }); }

        /// <summary>Mac-style menus that really act on the window in front, through its own shortcuts.</summary>
        IEnumerable<UIElement> Menus()
        {
            const int C = 0x11, S = 0x10, A = 0x12;
            var all = new (string, (string, int[])[])[] {
                (L.T("קובץ"), new[] { (L.T("חלון חדש"), new[]{C,0x4E}), (L.T("פתיחה…"), new[]{C,0x4F}), (L.T("שמירה"), new[]{C,0x53}), (L.T("הדפסה…"), new[]{C,0x50}), (L.T("סגירת החלון"), new[]{A,0x73}) }),
                (L.T("עריכה"), new[] { (L.T("ביטול הפעולה"), new[]{C,0x5A}), (L.T("ביצוע חוזר"), new[]{C,0x59}), (L.T("גזירה"), new[]{C,0x58}), (L.T("העתקה"), new[]{C,0x43}), (L.T("הדבקה"), new[]{C,0x56}), (L.T("בחירת הכול"), new[]{C,0x41}), (L.T("חיפוש…"), new[]{C,0x46}) }),
                (L.T("תצוגה"), new[] { (L.T("מסך מלא"), new[]{0x7A}), (L.T("הגדלה"), new[]{C,0xBB}), (L.T("הקטנה"), new[]{C,0xBD}), (L.T("גודל רגיל"), new[]{C,0x30}) }),
                (L.T("חלון"), new[] { (L.T("מזעור"), new[]{0x5B,0x28}), (L.T("הגדלה למסך"), new[]{0x5B,0x26}), (L.T("כל החלונות"), new[]{0x5B,0x09}), (L.T("הצגת שולחן העבודה"), new[]{0x5B,0x44}) }) };
            foreach (var g in all)
            {
                var items = g.Item2;
                yield return Btn(new TextBlock { Text = g.Item1 }, null, b =>
                {
                    var target = Shell.LastForeground; var m = NewMenu(b); foreach (var i in items) { var k = i; Add(m, k.Item1, target == IntPtr.Zero && k.Item2[0] != 0x5B ? (Action)null : () => { if (target != IntPtr.Zero) Native.SetForegroundWindow(target); Dispatcher.BeginInvoke(System.Windows.Threading.DispatcherPriority.Background, new Action(() => Native.Keys((int[])k.Item2.Clone()))); }); } m.IsOpen = true;
                });
            }
        }

        // ------------------------------------------------------------ indicators
        static string ActiveName()
        {
            var h = Shell.LastForeground; if (h == IntPtr.Zero || !Native.IsWindowVisible(h)) return Shell.Cfg.icons.ContainsKey("Microsoft.Windows.Explorer") && Shell.Cfg.launcher.title == "Launchpad" ? "Finder" : L.T("שולחן העבודה");
            string id = Apps.IdOf(h); if (id == "Microsoft.Windows.Explorer" && Shell.Cfg.launcher.title == "Launchpad") return "Finder"; return Apps.Current().FirstOrDefault(a => a.Id == id)?.Name ?? "";
        }
        static string Lang() { int t = Native.GetWindowThreadProcessId(Native.GetForegroundWindow(), out _); try { return CultureInfo.GetCultureInfo((int)(Native.GetKeyboardLayout(t).ToInt64() & 0xffff)).TwoLetterISOLanguageName.ToUpperInvariant() is var s && s == "HE" ? L.T("עב") : s; } catch { return ""; } }
        FrameworkElement Status()
        {
            var net = Glyph(""); var vol = Glyph(""); var bat = Glyph(""); var p = new StackPanel { Orientation = vert ? Orientation.Vertical : Orientation.Horizontal }; foreach (var g in new[] { net, vol, bat }) { g.Margin = vert ? new Thickness(0, 4, 0, 4) : new Thickness(5, 0, 5, 0); p.Children.Add(g); }
            int n = 0; ticks.Add(() =>
            {
                if (n++ % 25 != 0) return; bool wifi = false, up = false; foreach (var i in System.Net.NetworkInformation.NetworkInterface.GetAllNetworkInterfaces()) if (i.OperationalStatus == System.Net.NetworkInformation.OperationalStatus.Up && i.GetIPProperties().GatewayAddresses.Count > 0) { up = true; if (i.NetworkInterfaceType == System.Net.NetworkInformation.NetworkInterfaceType.Wireless80211) wifi = true; }
                net.Text = !up ? "" : wifi ? "" : ""; var s = System.Windows.Forms.SystemInformation.PowerStatus; bool has = (s.BatteryChargeStatus & System.Windows.Forms.BatteryChargeStatus.NoSystemBattery) == 0 && s.BatteryLifePercent <= 1;
                bat.Visibility = has ? Visibility.Visible : Visibility.Collapsed; if (has) bat.Text = ((char)(0xE850 + Math.Min(10, (int)(s.BatteryLifePercent * 10)))).ToString();
            });
            return Btn(p, L.T("רשת, עוצמת קול וסוללה"), b => Native.Keys(0x5B, 0x41));
        }
    }
}
