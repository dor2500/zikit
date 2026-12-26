using System.Collections.Generic;
using System.Globalization;
using System.IO;
using System.Reflection;
using System.Text.RegularExpressions;
using System.Web.Script.Serialization;
using System.Windows;
using System.Windows.Controls;

/// <summary>The program is written in Hebrew; on any other display language every text comes out in English (engine\en.json, made by build\texts.py).</summary>
static class L
{
    class Pattern { public string he, en; }
    class Book { public Dictionary<string, string> texts = new Dictionary<string, string>(); public List<Pattern> patterns = new List<Pattern>(); }
    public static readonly bool Hebrew = CultureInfo.CurrentUICulture.TwoLetterISOLanguageName == "he" && System.Array.IndexOf(System.Environment.GetCommandLineArgs(), "--english") < 0;
    static readonly Book book = Load();
    static Book Load() { if (Hebrew) return new Book(); using (var r = new StreamReader(Assembly.GetExecutingAssembly().GetManifestResourceStream("en.json"))) return new JavaScriptSerializer().Deserialize<Book>(r.ReadToEnd()); }
    public static string T(string s)
    {
        if (Hebrew || s == null) return s; if (book.texts.TryGetValue(s, out var e)) return e;
        foreach (var p in book.patterns) if (Regex.IsMatch(s, p.he)) return Regex.Replace(s, p.he, p.en); return s;
    }
    /// <summary>Texts written in the XAML.</summary>
    public static void Walk(DependencyObject o)
    {
        if (Hebrew) return; if (o is TextBlock t && t.Inlines.Count < 2 && !string.IsNullOrEmpty(t.Text) && t.GetBindingExpression(TextBlock.TextProperty) == null) t.Text = T(t.Text); if (o is ContentControl c && c.Content is string s) c.Content = T(s);
        string n = System.Windows.Automation.AutomationProperties.GetName(o); if (!string.IsNullOrEmpty(n)) System.Windows.Automation.AutomationProperties.SetName(o, T(n));
        foreach (var x in LogicalTreeHelper.GetChildren(o)) if (x is DependencyObject d) Walk(d);
    }
}
