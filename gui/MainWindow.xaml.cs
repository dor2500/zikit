using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.IO;
using System.Linq;
using System.Text;
using System.Web.Script.Serialization;
using System.Windows;
using System.Windows.Controls;
using System.Windows.Input;
using System.Windows.Media;
using System.Windows.Media.Imaging;

namespace Zikit
{
    public class Look
    {
        public string id, name, nameEn, family, desc, descEn, kit; public int year;
        public string Name => L.Hebrew ? name : nameEn ?? name; public string Desc => L.Hebrew ? desc : descEn ?? desc; public int Year => year; public string NowText => L.T("פעיל עכשיו"); public BitmapImage Thumb { get; set; } public Visibility NowVisible { get; set; } = Visibility.Collapsed;
    }
    class Catalogue { public List<Look> themes = new List<Look>(); }

    public partial class MainWindow : Window
    {
        static readonly string Engine = Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "engine"), Data = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.CommonApplicationData), "Zikit");
        readonly List<Look> all; readonly bool first = Environment.GetCommandLineArgs().Contains("--first"); bool working; Action onB1, onB2;

        public MainWindow()
        {
            InitializeComponent(); L.Walk(this); if (!L.Hebrew) FlowDirection = FlowDirection.LeftToRight;
            var area = SystemParameters.WorkArea; MinHeight = Math.Min(MinHeight, area.Height - 16); MinWidth = Math.Min(MinWidth, area.Width - 16); Height = Math.Min(Height, area.Height - 16); Width = Math.Min(Width, area.Width - 16);   // small screens
            try { all = new JavaScriptSerializer { MaxJsonLength = int.MaxValue }.Deserialize<Catalogue>(File.ReadAllText(Path.Combine(Engine, "themes.json"))).themes; }
            catch (Exception e) { MessageBox.Show(L.T("התיקייה engine לא נמצאה ליד התוכנה, או שהקובץ themes.json פגום.\n\n") + e.Message, Title, MessageBoxButton.OK, MessageBoxImage.Error, MessageBoxResult.OK, L.Hebrew ? MessageBoxOptions.RtlReading | MessageBoxOptions.RightAlign : 0); Environment.Exit(1); }
            foreach (var l in all) l.Thumb = Picture(l.id, 300); Closing += (s, e) => e.Cancel = working; Mark(); Fill();
            // --first: opened once by a fresh installation
            if (first) { Head.Text = L.T("איזו גרסה להתקין?"); Back.Content = L.T("להישאר עם המראה הנוכחי"); Back.IsEnabled = true; Closed += (s, e) => Done(); }
        }
        /// <summary>The installation asked once; from now on the program is opened from the Start menu.</summary>
        static void Done() { try { Process.Start(new ProcessStartInfo("schtasks.exe", "/delete /tn ZikitLook /f") { UseShellExecute = false, CreateNoWindow = true }); } catch { } }
        static BitmapImage Picture(string id, int width)
        {
            string f = Path.Combine(Engine, "previews", id + ".jpg"); if (!File.Exists(f)) return null;
            var b = new BitmapImage(); b.BeginInit(); b.CacheOption = BitmapCacheOption.OnLoad; b.DecodePixelWidth = width * 3 / 2; b.UriSource = new Uri(f); b.EndInit(); b.Freeze(); return b;
        }
        static string Current { get { try { return File.ReadLines(Path.Combine(Data, "current.txt")).First().Trim(); } catch { return "original"; } } }
        void Mark() { string c = Current; foreach (var l in all) l.NowVisible = l.id == c ? Visibility.Visible : Visibility.Collapsed; Back.IsEnabled = first || c != "original"; }

        // ---------------------------------------------------------------- gallery
        void Filter(object s, RoutedEventArgs e) { if (all != null) Fill(); }
        void Fill()
        {
            string fam = (string)Tabs.Children.OfType<RadioButton>().First(r => r.IsChecked == true).Tag, q = Find.Text.Trim(); var keep = Cards.SelectedItem as Look;
            var l = all.Where(x => (fam == "" || x.family == fam) && (q == "" || x.Name.IndexOf(q, StringComparison.OrdinalIgnoreCase) >= 0 || x.Desc.IndexOf(q, StringComparison.OrdinalIgnoreCase) >= 0)).ToList();
            Cards.ItemsSource = l; Empty.Visibility = l.Count == 0 ? Visibility.Visible : Visibility.Collapsed; Cards.SelectedItem = keep != null && l.Contains(keep) ? keep : l.FirstOrDefault(x => x.id == Current) ?? l.FirstOrDefault();
        }
        void Pick(object s, SelectionChangedEventArgs e)
        {
            var l = Cards.SelectedItem as Look; Go.IsEnabled = l != null; PickName.Text = l?.Name ?? ""; PickDesc.Text = l == null ? "" : l.Desc + (l.kit != null ? L.T("  ·  דורש הפעלה מחדש בסוף") : "");
        }
        void CardsDouble(object s, MouseButtonEventArgs e) { if (e.OriginalSource is DependencyObject d && ItemsControl.ContainerFromElement(Cards, d) != null) GoClick(s, e); }
        void GoClick(object s, RoutedEventArgs e) { if (Cards.SelectedItem is Look l) Apply(l.id, l.Name, false); }
        void BackClick(object s, RoutedEventArgs e) { if (first && Current == "original") { Close(); return; } Apply("original", L.T("העיצוב המקורי שלך"), false); }

        // ---------------------------------------------------------------- running the engine
        void Apply(string id, string name, bool trust)
        {
            working = true; Busy.Visibility = Visibility.Visible; BusyButtons.Visibility = Visibility.Collapsed; BusyBar.Visibility = Visibility.Visible; BusyBar.Value = 0; BusyPic.ImageSource = Picture(id, 560); ((Border)((StackPanel)Busy.Children[0]).Children[0]).Visibility = BusyPic.ImageSource == null ? Visibility.Collapsed : Visibility.Visible;
            BusyTitle.Text = id == "original" ? L.T("מחזיר את העיצוב המקורי") : L.T("מחיל את ") + name; BusyStep.Text = L.T("מתחיל…"); bool restart = false; string error = null, ask = null;
            var p = new Process { StartInfo = new ProcessStartInfo(Path.Combine(Environment.SystemDirectory, @"WindowsPowerShell\v1.0\powershell.exe"), $"-NoProfile -ExecutionPolicy Bypass -File \"{Path.Combine(Engine, "Apply.ps1")}\" -Theme {id}{(trust ? " -TrustStyle" : "")}") { UseShellExecute = false, CreateNoWindow = true, RedirectStandardOutput = true, StandardOutputEncoding = Encoding.UTF8 }, EnableRaisingEvents = true };
            p.OutputDataReceived += (s, e) => Dispatcher.BeginInvoke(new Action(() =>
            {
                string t = e.Data ?? ""; if (t.StartsWith("@@STEP ")) { BusyStep.Text = L.T(t.Substring(7)) + "…"; BusyBar.Value++; } else if (t == "@@RESTART") restart = true; else if (t.StartsWith("@@ERROR ")) error = L.T(t.Substring(8)); else if (t.StartsWith("@@ASKTRUST ")) ask = t.Substring(11);
            }));
            p.Exited += (s, e) => { p.WaitForExit(); int code = p.ExitCode; Dispatcher.BeginInvoke(System.Windows.Threading.DispatcherPriority.Background, new Action(() => Finish(id, name, code, restart, error, ask))); };
            p.Start(); p.BeginOutputReadLine();
        }
        void Finish(string id, string name, int code, bool restart, string error, string ask)
        {
            working = false; BusyBar.Visibility = Visibility.Collapsed; BusyButtons.Visibility = Visibility.Visible; Mark(); Fill(); Topmost = true; Activate(); Topmost = false;
            if (ask != null)
            {
                BusyTitle.Text = L.T("Windows Defender חסם קובץ אחד"); BusyStep.Text = L.T("Defender מזהה בטעות את קובץ סגנון החלונות של הערכה הזאת. הקובץ מכיל תמונות והגדרות בלבד. כדי להמשיך צריך להחריג את הקובץ הזה, ורק אותו:\n") + ask;
                Ask(L.T("להחריג את הקובץ ולהמשיך"), () => Apply(id, name, true), L.T("לוותר ולחזור לעיצוב המקורי"), () => Apply("original", L.T("העיצוב המקורי שלך"), false));
            }
            else if (code != 0 || error != null)
            {
                BusyTitle.Text = L.T("הערכה לא הוחלה"); BusyStep.Text = (error ?? L.T("המנוע נעצר באמצע.")) + L.T("\nאפשר לנסות שוב, או לחזור לעיצוב המקורי."); Ask(L.T("לנסות שוב"), () => Apply(id, name, false), L.T("סגירה"), Close_);
            }
            else if (restart)
            {
                BusyTitle.Text = id == "original" ? L.T("העיצוב המקורי חזר") : name + L.T(" מותקן"); BusyStep.Text = L.T("כדי שהכול ייראה נכון, כולל מסך הכניסה, צריך להפעיל מחדש את המחשב. כדאי לשמור קודם עבודה פתוחה.");
                if (first) Done(); Ask(L.T("להפעיל מחדש עכשיו"), () => Process.Start(new ProcessStartInfo("shutdown.exe", "/r /t 0") { UseShellExecute = false, CreateNoWindow = true }), L.T("אחר כך"), Close_);
            }
            else { BusyTitle.Text = id == "original" ? L.T("העיצוב המקורי חזר") : name + L.T(" מוכן"); BusyStep.Text = L.T("אפשר להחליף ערכה בכל רגע."); Ask(L.T("סיום"), Close_, null, null); }
        }
        void Ask(string a, Action x, string b, Action y) { B1.Content = a; onB1 = x; B2.Content = b; onB2 = y; B2.Visibility = b == null ? Visibility.Collapsed : Visibility.Visible; B1.Focus(); }
        void B1Click(object s, RoutedEventArgs e) => onB1?.Invoke();
        void B2Click(object s, RoutedEventArgs e) => onB2?.Invoke();
        void Close_() => Busy.Visibility = Visibility.Collapsed;
    }
}
