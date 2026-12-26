using System;
using System.Linq;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Input;
using System.Windows.Interop;
using System.Windows.Media;
using System.Windows.Media.Animation;
using System.Windows.Media.Effects;
using System.Windows.Media.Imaging;

namespace ZikitShell
{
    /// <summary>The application menu: "grid" fills the screen (GNOME, Launchpad), "menu" is a panel next to the bar (Plasma, Cinnamon).</summary>
    class Launcher : Window
    {
        readonly Launch c = Shell.Cfg.launcher; readonly TextBox find = new TextBox(); readonly WrapPanel tiles = new WrapPanel(); readonly StackPanel list = new StackPanel(); readonly Border panel = new Border(); bool closing; DateTime closedAt;
        bool Grid_ => c.style == "grid";

        public Launcher()
        {
            Title = "ZikitShell"; WindowStyle = WindowStyle.None; AllowsTransparency = true; ShowInTaskbar = false; Topmost = true; ResizeMode = ResizeMode.NoResize; WindowStartupLocation = WindowStartupLocation.Manual; Background = Brushes.Transparent;
            FlowDirection = Shell.Rtl ? FlowDirection.RightToLeft : FlowDirection.LeftToRight; FontFamily = new FontFamily(Shell.Cfg.font); Foreground = Shell.B(c.fg); FontSize = 13;
            find.Background = Shell.B(c.panel); find.Foreground = Shell.B(c.fg); find.CaretBrush = Shell.B(c.fg); find.BorderThickness = new Thickness(0); find.FontSize = 15; find.VerticalContentAlignment = VerticalAlignment.Center; find.Padding = new Thickness(12, 7, 12, 7);
            find.Resources.Add(typeof(Border), new Style(typeof(Border)) { Setters = { new Setter(Border.CornerRadiusProperty, new CornerRadius(Math.Min(18, c.radius + 4))) } }); find.TextChanged += (s, e) => Fill();
            var hint = new TextBlock { Text = L.T("חיפוש…"), Opacity = .55, IsHitTestVisible = false, VerticalAlignment = VerticalAlignment.Center, Margin = new Thickness(16, 0, 16, 0), FontSize = 15 }; find.TextChanged += (s, e) => hint.Visibility = find.Text == "" ? Visibility.Visible : Visibility.Collapsed;
            var search = new Grid { Children = { find, hint } }; var scroll = new ScrollViewer { VerticalScrollBarVisibility = ScrollBarVisibility.Hidden, Focusable = false, Content = Grid_ ? tiles : (UIElement)list };
            var d = new DockPanel(); DockPanel.SetDock(search, Dock.Top); d.Children.Add(search);
            if (Grid_) { search.Width = 340; search.Margin = new Thickness(0, 46, 0, 26); tiles.HorizontalAlignment = HorizontalAlignment.Center; scroll.Margin = new Thickness(80, 0, 80, 60); panel.Background = Shell.B(c.bg); }
            else
            {
                search.Margin = new Thickness(12); var foot = new DockPanel { LastChildFill = false, Margin = new Thickness(14, 8, 14, 10) }; DockPanel.SetDock(foot, Dock.Bottom);
                foot.Children.Add(new TextBlock { Text = Environment.UserName, FontWeight = FontWeights.SemiBold, VerticalAlignment = VerticalAlignment.Center }); var pw = Link("", () => { var m = new ContextMenu(); Bar.AddPower(m); m.FlowDirection = FlowDirection; m.IsOpen = true; }); DockPanel.SetDock(pw, Dock.Right); foot.Children.Add(pw); var st = Link("", () => { Hide_(); Bar.Open("ms-settings:"); }); DockPanel.SetDock(st, Dock.Right); foot.Children.Add(st);
                d.Children.Add(foot); scroll.Margin = new Thickness(8, 0, 8, 0); panel.Background = Shell.B(c.bg); panel.CornerRadius = new CornerRadius(c.radius); panel.Margin = new Thickness(10); panel.BorderBrush = Shell.B("#33808080"); panel.BorderThickness = new Thickness(1); panel.Effect = new DropShadowEffect { BlurRadius = 18, ShadowDepth = 3, Opacity = .4 };
            }
            d.Children.Add(scroll); panel.Child = d; Content = panel; Apps.Loaded += Fill; Deactivated += (s, e) => Hide_();
            PreviewKeyDown += (s, e) => { if (e.Key == Key.Escape) Hide_(); if (e.Key == Key.Enter) { var a = Match().FirstOrDefault(); if (a != null) Run(a); } };
            if (Grid_) MouseLeftButtonUp += (s, e) => { if (e.OriginalSource is Border || e.OriginalSource is ScrollViewer || e.OriginalSource is Grid) Hide_(); };
        }
        FrameworkElement Link(string g, Action a) { var b = new Border { Background = Brushes.Transparent, Padding = new Thickness(8), CornerRadius = new CornerRadius(6), Child = new TextBlock { Text = g, FontFamily = new FontFamily("Segoe Fluent Icons, Segoe MDL2 Assets"), FontSize = 16 } }; b.MouseEnter += (s, e) => b.Background = Shell.B(c.panel); b.MouseLeave += (s, e) => b.Background = Brushes.Transparent; b.MouseLeftButtonUp += (s, e) => { e.Handled = true; a(); }; return b; }
        System.Collections.Generic.IEnumerable<App> Match() => Apps.Installed.Where(a => find.Text == "" || a.Name.IndexOf(find.Text, StringComparison.CurrentCultureIgnoreCase) >= 0);
        void Run(App a) { Hide_(); a.Launch(); }

        void Fill()
        {
            tiles.Children.Clear(); list.Children.Clear(); double z = c.icon;
            foreach (var x in Match().Take(300))
            {
                var a = x; var im = new Image { Source = a.Icon, Width = Grid_ ? z : 28, Height = Grid_ ? z : 28, FlowDirection = FlowDirection.LeftToRight }; RenderOptions.SetBitmapScalingMode(im, BitmapScalingMode.HighQuality);
                var t = new TextBlock { Text = a.Name, FlowDirection = a.Name.Any(ch => ch >= 0x590 && ch <= 0x5FF) ? FlowDirection.RightToLeft : FlowDirection.LeftToRight, TextTrimming = TextTrimming.CharacterEllipsis, VerticalAlignment = VerticalAlignment.Center }; var p = new StackPanel { Orientation = Grid_ ? Orientation.Vertical : Orientation.Horizontal }; p.Children.Add(im); p.Children.Add(t);
                if (Grid_) { t.TextAlignment = TextAlignment.Center; t.Margin = new Thickness(0, 8, 0, 0); } else t.Margin = new Thickness(12, 0, 0, 0);
                var b = new Border { Child = p, Background = Brushes.Transparent, CornerRadius = new CornerRadius(Grid_ ? 14 : 6), Padding = Grid_ ? new Thickness(10, 14, 10, 12) : new Thickness(8, 5, 8, 5), Width = Grid_ ? z + 60 : double.NaN, Margin = new Thickness(Grid_ ? 6 : 0) };
                b.MouseEnter += (s, e) => b.Background = Shell.B(c.panel); b.MouseLeave += (s, e) => b.Background = Brushes.Transparent; b.MouseLeftButtonUp += (s, e) => { e.Handled = true; Run(a); }; (Grid_ ? (Panel)tiles : list).Children.Add(b);
            }
        }
        public void Toggle(Bar near = null, FrameworkElement at = null)
        {
            if (IsVisible) { Hide_(); return; } if ((DateTime.Now - closedAt).TotalMilliseconds < 250) return;
            near = near ?? Shell.Bars.FirstOrDefault(); find.Text = ""; Fill(); var wa = SystemParameters.WorkArea;
            if (Grid_) { Left = wa.Left; Top = wa.Top; Width = wa.Width; Height = wa.Height; }
            else
            {
                Width = 440; Height = Math.Min(620, wa.Height); double x = Shell.Rtl ? wa.Right - Width : wa.Left; if (at != null) { var p = at.PointToScreen(new Point(0, 0)); double k = PresentationSource.FromVisual(at).CompositionTarget.TransformFromDevice.M11; x = p.X * k - (Shell.Rtl ? Width : 0); }
                if (c.center) x = wa.Left + (wa.Width - Width) / 2; Left = Math.Max(wa.Left, Math.Min(x, wa.Right - Width)); bool top = near != null && near.Top < 50 && near.ActualHeight < 200 && near.ActualWidth > 400; Top = top ? wa.Top : wa.Bottom - Height;
            }
            Opacity = 0; Show(); Activate(); Native.SetForegroundWindow(new WindowInteropHelper(this).Handle); find.Focus(); BeginAnimation(OpacityProperty, new DoubleAnimation(0, 1, TimeSpan.FromMilliseconds(130)));
        }
        void Hide_() { if (closing || !IsVisible) return; closing = true; closedAt = DateTime.Now; Hide(); closing = false; }
    }
}
