// Chumbo Grosso: a janela. Instala, atualiza, abre o jogo e desinstala. O trabalho pesado esta em Nucleo.cs.
// Compila no csc do Windows (.NET Framework 4, C# 5): python ferramentas/lanca.py --so-instalador
using System;
using System.Collections.Generic;
using System.Diagnostics;
using System.Drawing;
using System.Drawing.Drawing2D;
using System.Drawing.Text;
using System.IO;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Runtime.InteropServices.ComTypes;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;
using System.Threading;
using System.Windows.Forms;
using Microsoft.Win32;

[assembly: AssemblyTitle("Chumbo Grosso")]
[assembly: AssemblyProduct("Chumbo Grosso")]
[assembly: AssemblyDescription("Instala e atualiza o Chumbo Grosso")]
[assembly: AssemblyVersion(ChumboGrosso.Programa.VERSAO + ".0")]
[assembly: AssemblyFileVersion(ChumboGrosso.Programa.VERSAO + ".0")]

namespace ChumboGrosso
{
    public static class Programa
    {
        /// Suba este numero quando mudar o instalador: e por ele que os instalados se trocam sozinhos
        public const string VERSAO = "1.0.1";
        public const string LANCADOR = "Chumbo Grosso.exe";

        public static string Raiz; public static bool Instalado; public static Rede Rede; public static bool Teste;
        public static string Eu { get { return Assembly.GetExecutingAssembly().Location; } }
        public static bool NoWindows { get { return Environment.OSVersion.Platform == PlatformID.Win32NT; } }

        [STAThread]
        static int Main(string[] args)
        {
            bool procurar = false, silencioso = false, tirar = false; string baseLocal = null, raiz = null; int esperar = 0, escala = 0;
            for (int i = 0; i < args.Length; i++)
            {
                string a = args[i], prox = i + 1 < args.Length ? args[i + 1] : "";
                if (a == "--procurar") procurar = true;
                else if (a == "--silencioso") silencioso = true;
                else if (a == "--desinstalar") tirar = true;
                else if (a == "--esperar") { int.TryParse(prox, out esperar); i++; }
                else if (a == "--base") { baseLocal = prox; i++; }          // so pros testes, e so aceita 127.0.0.1
                else if (a == "--raiz") { raiz = prox; i++; }
                else if (a == "--escala") { int.TryParse(prox, out escala); i++; }     // 125 ou 150, pra ver a janela em outra escala
            }
            try { Rede = new Rede(baseLocal); } catch (Falha f) { Console.Error.WriteLine(f.Message); return 2; }
            Teste = baseLocal != null;
            Raiz = Teste && raiz != null ? Path.GetFullPath(raiz) : Sistema.AcharRaiz();
            if (esperar > 0) try { Process.GetProcessById(esperar).WaitForExit(20000); } catch (Exception) { }

            bool minha;
            using (Mutex so1 = new Mutex(false, "ChumboGrossoInstalador"))
            {
                try { minha = so1.WaitOne(procurar || esperar > 0 ? 8000 : 300); } catch (AbandonedMutexException) { minha = true; }
                if (!minha) return 3;
                try
                {
                    try { File.Delete(Path.Combine(Raiz, LANCADOR + ".velho")); } catch (Exception) { }
                    Obra o = new Obra(Raiz, Rede);
                    try { o.Recuperar(); } catch (Exception) { }
                    Instalado = o.Instalado() != null;
                    if (silencioso) return tirar ? Quieto(delegate { Sistema.Desinstalar(Raiz, false); }) : Quieto(delegate { Servico.Atualizar(o, null, null); });
                    Application.EnableVisualStyles();
                    Application.SetCompatibleTextRenderingDefault(false);
                    Application.Run(new Janela(o, procurar, tirar, Teste ? escala : 0));
                    return 0;
                }
                finally { so1.ReleaseMutex(); }
            }
        }

        static int Quieto(Action faz)
        {
            try { faz(); return 0; }
            catch (Exception e) { Console.Error.WriteLine(e.Message); return 1; }
        }
    }

    /// O que a janela e o modo silencioso fazem igual
    public static class Servico
    {
        /// Instala ou atualiza de ponta a ponta. Devolve falso se teve que trocar o proprio instalador e reabrir
        public static bool Atualizar(Obra o, Manifesto m, string codigo)
        {
            if (m == null) m = Programa.Rede.BaixarManifesto(Programa.Rede.Procurar(15000).Tag);
            string novo = null;
            if (Util.Compara(m.InstaladorVersao, Programa.VERSAO) > 0) novo = o.BaixarInstalador(m, Programa.Raiz);
            if (m.Formato > Manifesto.FORMATO)
            {
                if (novo == null) throw new Falha("Esta versão precisa de um instalador mais novo. Baixe de novo na página do jogo.");
                Sistema.PorLancador(Programa.Raiz, novo);
                File.Delete(novo);
                Process.Start(Path.Combine(Programa.Raiz, Programa.LANCADOR), "--procurar --esperar " + Process.GetCurrentProcess().Id);
                return false;
            }
            Manifesto tem = o.Instalado();
            bool igual = tem != null && tem.Texto == m.Texto;
            if (!igual) o.Montar(m, codigo ?? Sistema.LerCodigo());
            Sistema.PorLancador(Programa.Raiz, novo ?? Programa.Eu);
            if (novo != null) File.Delete(novo);
            Sistema.Registrar(Programa.Raiz, m);
            Programa.Instalado = true;
            return true;
        }

        public static Process Jogar(Obra o)
        {
            Manifesto m = o.Instalado();
            if (m == null) throw new Falha("O jogo não está inteiro. Clique em Atualizar pra consertar.");
            ProcessStartInfo i = new ProcessStartInfo(Path.Combine(o.Jogo, m.Exe));
            i.WorkingDirectory = o.Jogo;
            i.UseShellExecute = false;
            try { return Process.Start(i); }
            catch (Exception e) { throw new Falha("O Windows não deixou abrir o jogo. Veja se o antivírus não segurou o arquivo.", e); }
        }
    }

    [ComImport, Guid("00021401-0000-0000-C000-000000000046")]
    class AtalhoDoWindows { }

    [ComImport, InterfaceType(ComInterfaceType.InterfaceIsIUnknown), Guid("000214F9-0000-0000-C000-000000000046")]
    interface IShellLinkW
    {
        void GetPath([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder arq, int max, IntPtr dados, uint como);
        void GetIDList(out IntPtr p);
        void SetIDList(IntPtr p);
        void GetDescription([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder t, int max);
        void SetDescription([MarshalAs(UnmanagedType.LPWStr)] string t);
        void GetWorkingDirectory([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder t, int max);
        void SetWorkingDirectory([MarshalAs(UnmanagedType.LPWStr)] string t);
        void GetArguments([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder t, int max);
        void SetArguments([MarshalAs(UnmanagedType.LPWStr)] string t);
        void GetHotkey(out short t);
        void SetHotkey(short t);
        void GetShowCmd(out int t);
        void SetShowCmd(int t);
        void GetIconLocation([Out, MarshalAs(UnmanagedType.LPWStr)] StringBuilder t, int max, out int i);
        void SetIconLocation([MarshalAs(UnmanagedType.LPWStr)] string t, int i);
        void SetRelativePath([MarshalAs(UnmanagedType.LPWStr)] string t, uint r);
        void Resolve(IntPtr janela, uint como);
        void SetPath([MarshalAs(UnmanagedType.LPWStr)] string t);
    }

    /// Atalho, registro, codigo guardado
    public static class Sistema
    {
        const string CHAVE = @"Software\Microsoft\Windows\CurrentVersion\Uninstall\ChumboGrosso";

        public static string AcharRaiz()
        {
            string aqui = Path.GetDirectoryName(Programa.Eu);
            if (Path.GetFileName(Programa.Eu) == Programa.LANCADOR && (Directory.Exists(Path.Combine(aqui, Obra.PASTA_JOGO)) || Directory.Exists(Path.Combine(aqui, "jogo.velho")))) return aqui;
            try
            {
                using (RegistryKey k = Registry.CurrentUser.OpenSubKey(CHAVE))
                {
                    string p = k == null ? null : k.GetValue("InstallLocation") as string;
                    if (!string.IsNullOrEmpty(p) && File.Exists(Path.Combine(p, Programa.LANCADOR))) return p;
                }
            }
            catch (Exception) { }
            return Path.Combine(Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "Programs"), "Chumbo Grosso");
        }

        static string[] Atalhos()
        {
            return new string[] {
                Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.Programs), "Chumbo Grosso.lnk"),
                Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory), "Chumbo Grosso.lnk") };
        }

        /// O Windows deixa renomear um exe aberto, so nao deixa escrever por cima
        public static void PorLancador(string raiz, string fonte)
        {
            string alvo = Path.Combine(raiz, Programa.LANCADOR), velho = alvo + ".velho";
            if (string.Equals(Path.GetFullPath(fonte), Path.GetFullPath(alvo), StringComparison.OrdinalIgnoreCase)) return;
            Directory.CreateDirectory(raiz);
            string t = alvo + ".tmp";
            // le e escreve em vez de copiar: a copia levaria junto a marca de "veio da internet", e o Windows perguntaria de novo no atalho
            File.WriteAllBytes(t, File.ReadAllBytes(fonte));
            bool tinha = File.Exists(alvo);
            if (tinha) { if (File.Exists(velho)) Util.Insiste(delegate { File.Delete(velho); }, 5); Util.Insiste(delegate { File.Move(alvo, velho); }, 5); }
            try { Util.Insiste(delegate { File.Move(t, alvo); }, 5); }
            catch (Exception) { if (tinha) File.Move(velho, alvo); throw; }
        }

        public static void Registrar(string raiz, Manifesto m)
        {
            if (!Programa.NoWindows || Programa.Teste) return;
            string exe = Path.Combine(raiz, Programa.LANCADOR);
            bool primeira;
            using (RegistryKey k = Registry.CurrentUser.OpenSubKey(CHAVE)) primeira = k == null;
            using (RegistryKey k = Registry.CurrentUser.CreateSubKey(CHAVE))
            {
                long tam = 0;
                foreach (Arquivo a in m.Arquivos) tam += a.Tam;
                k.SetValue("DisplayName", "Chumbo Grosso");
                k.SetValue("DisplayVersion", m.Versao);
                k.SetValue("DisplayIcon", exe);
                k.SetValue("Publisher", "TavinHVM");
                k.SetValue("InstallLocation", raiz);
                k.SetValue("InstallDate", DateTime.Now.ToString("yyyyMMdd"));
                k.SetValue("UninstallString", "\"" + exe + "\" --desinstalar");
                k.SetValue("QuietUninstallString", "\"" + exe + "\" --desinstalar --silencioso");
                k.SetValue("EstimatedSize", (int)Math.Min(int.MaxValue, tam / 1024), RegistryValueKind.DWord);
                k.SetValue("NoModify", 1, RegistryValueKind.DWord);
                k.SetValue("NoRepair", 1, RegistryValueKind.DWord);
            }
            string[] at = Atalhos();
            // quem apagou o atalho da area de trabalho nao quer ele de volta a cada atualizacao
            for (int i = 0; i < at.Length; i++) if (i == 0 || primeira) try { Atalho(at[i], exe, raiz); } catch (Exception) { }
        }

        static void Atalho(string lnk, string exe, string pasta)
        {
            Directory.CreateDirectory(Path.GetDirectoryName(lnk));
            IShellLinkW l = (IShellLinkW)new AtalhoDoWindows();
            l.SetPath(exe);
            l.SetWorkingDirectory(pasta);
            l.SetDescription("Goiânia, dezembro de 1994");
            l.SetIconLocation(exe, 0);
            ((IPersistFile)l).Save(lnk, true);
            Marshal.ReleaseComObject(l);
        }

        static string PastaDoCodigo { get { return Programa.Teste ? Programa.Raiz + ".dados" : Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), "Chumbo Grosso"); } }
        static readonly byte[] TEMPERO = Encoding.ASCII.GetBytes("ChumboGrosso/rostos");

        /// O Windows cifra com a conta da pessoa: copiar o arquivo pra outro computador nao serve de nada
        public static void GuardarCodigo(string c)
        {
            Directory.CreateDirectory(PastaDoCodigo);
            File.WriteAllBytes(Path.Combine(PastaDoCodigo, "codigo.dat"), ProtectedData.Protect(Encoding.UTF8.GetBytes(c), TEMPERO, DataProtectionScope.CurrentUser));
        }
        public static string LerCodigo()
        {
            try { return Encoding.UTF8.GetString(ProtectedData.Unprotect(File.ReadAllBytes(Path.Combine(PastaDoCodigo, "codigo.dat")), TEMPERO, DataProtectionScope.CurrentUser)); }
            catch (Exception) { return null; }
        }

        /// Pasta user:// do Godot
        public static string Partidas { get { return Path.Combine(Path.Combine(Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.ApplicationData), "Godot"), "app_userdata"), "Chumbo Grosso"); } }

        /// Apaga so o que o instalador criou, pelo nome. Se alguem guardou outra coisa na pasta, ela fica
        public static void Desinstalar(string raiz, bool partidas)
        {
            string jogo = Path.Combine(raiz, Obra.PASTA_JOGO), velho = Path.Combine(raiz, "jogo.velho");
            if (Directory.Exists(jogo))
            {
                Util.ApagaPasta(velho);
                try { Util.Insiste(delegate { Directory.Move(jogo, velho); }, 6); }
                catch (Exception e) { throw new Falha("O jogo está aberto. Feche ele e tente de novo.", e); }
            }
            foreach (string p in new string[] { "jogo.velho", "jogo.novo", "rostos.novo" }) Util.ApagaPasta(Path.Combine(raiz, p));
            foreach (string f in new string[] { "instalador.novo", Programa.LANCADOR + ".velho", Programa.LANCADOR + ".tmp" }) try { File.Delete(Path.Combine(raiz, f)); } catch (Exception) { }
            Util.ApagaPasta(PastaDoCodigo);
            if (!Programa.NoWindows || Programa.Teste) return;
            foreach (string a in Atalhos()) try { File.Delete(a); } catch (Exception) { }
            if (partidas) Util.ApagaPasta(Partidas);
            Registry.CurrentUser.DeleteSubKeyTree(CHAVE, false);
            // um programa nao apaga a si mesmo aberto: deixa o cmd esperar ele fechar. O rmdir sem /s so tira a pasta se ela ficou vazia
            ProcessStartInfo i = new ProcessStartInfo(Path.Combine(Environment.SystemDirectory, "cmd.exe"),
                "/d /c \"ping -n 4 127.0.0.1 >nul & del /f /q \"" + Path.Combine(raiz, Programa.LANCADOR) + "\" & rmdir \"" + raiz + "\"\"");
            i.CreateNoWindow = true; i.UseShellExecute = false; i.WorkingDirectory = Path.GetTempPath();
            Process.Start(i);
        }
    }

    static class Cor
    {
        public static readonly Color Papel = Color.FromArgb(222, 214, 196), Fraco = Color.FromArgb(142, 137, 126), Sangue = Color.FromArgb(158, 27, 22), Vivo = Color.FromArgb(188, 36, 28), Fundo = Color.FromArgb(9, 9, 10), Trilho = Color.FromArgb(42, 41, 40);
    }

    static class Letra
    {
        static readonly PrivateFontCollection _todas = new PrivateFontCollection();
        static FontFamily _maquina, _titulo;
        static readonly Dictionary<string, Font> _feitas = new Dictionary<string, Font>();
        public static float Escala = 1f;

        public static Stream Recurso(string n) { return Assembly.GetExecutingAssembly().GetManifestResourceStream(n); }
        static FontFamily Carrega(string n)
        {
            using (Stream s = Recurso(n))
            {
                byte[] b = new byte[s.Length];
                Cofre.Cheio(s, b, b.Length);
                string p = Path.Combine(Path.GetTempPath(), "ChumboGrosso-" + Programa.VERSAO + "-" + n);
                try { if (!File.Exists(p) || new FileInfo(p).Length != b.Length) File.WriteAllBytes(p, b); } catch (IOException) { }
                HashSet<string> antes = new HashSet<string>();
                foreach (FontFamily f in _todas.Families) antes.Add(f.Name);
                _todas.AddFontFile(p);
                foreach (FontFamily f in _todas.Families)
                {
                    if (antes.Contains(f.Name)) continue;
                    FontFamily usa = Programa.NoWindows ? f : new FontFamily(f.Name);       // o mono dos testes so desenha letra instalada
                    using (Font x = new Font(usa, 20, FontStyle.Regular, GraphicsUnit.Pixel)) x.GetHeight();       // se nao presta, estoura aqui e fica a letra do Windows
                    return usa;
                }
            }
            throw new ArgumentException(n);
        }
        public static void Abrir()
        {
            try { _maquina = Carrega("maquina.ttf"); } catch (Exception) { _maquina = FontFamily.GenericSerif; }
            try { _titulo = Carrega("bebas.ttf"); } catch (Exception) { _titulo = FontFamily.GenericSansSerif; }
        }
        public static Font De(bool titulo, float tam)
        {
            string k = titulo + "|" + tam;
            Font f;
            if (!_feitas.TryGetValue(k, out f)) { f = new Font(titulo ? _titulo : _maquina, tam * Escala, FontStyle.Regular, GraphicsUnit.Pixel); _feitas[k] = f; }
            return f;
        }
    }

    /// Principal: a unica coisa vermelha da janela. Os outros sao so a palavra, com o risco do lado, igual ao menu do jogo
    class Botao : Button
    {
        public bool Principal; bool _dentro;
        public Botao()
        {
            SetStyle(ControlStyles.UserPaint | ControlStyles.AllPaintingInWmPaint | ControlStyles.OptimizedDoubleBuffer | ControlStyles.SupportsTransparentBackColor, true);
            BackColor = Color.Transparent;
            Cursor = Cursors.Hand;
        }
        protected override void OnMouseEnter(EventArgs e) { _dentro = true; Invalidate(); base.OnMouseEnter(e); }
        protected override void OnMouseLeave(EventArgs e) { _dentro = false; Invalidate(); base.OnMouseLeave(e); }
        protected override void OnPaint(PaintEventArgs e)
        {
            Graphics g = e.Graphics;
            InvokePaintBackground(this, e);
            g.TextRenderingHint = TextRenderingHint.AntiAliasGridFit;
            bool aceso = Enabled && (_dentro || Focused);
            using (StringFormat f = new StringFormat())
            {
                f.LineAlignment = StringAlignment.Center;
                f.FormatFlags = StringFormatFlags.NoWrap;
                if (Principal)
                {
                    using (SolidBrush b = new SolidBrush(!Enabled ? Cor.Trilho : _dentro ? Cor.Vivo : Cor.Sangue)) g.FillRectangle(b, ClientRectangle);
                    if (Focused) using (Pen p = new Pen(Color.FromArgb(120, Cor.Papel), Math.Max(1, (int)Letra.Escala))) g.DrawRectangle(p, 2 * Letra.Escala, 2 * Letra.Escala, Width - 1 - 4 * Letra.Escala, Height - 1 - 4 * Letra.Escala);
                    f.Alignment = StringAlignment.Center;
                    RectangleF r = new RectangleF(0, 2 * Letra.Escala, Width, Height);
                    using (SolidBrush b = new SolidBrush(Color.FromArgb(244, 240, 230))) g.DrawString(Text.ToUpper(), Letra.De(true, 25), b, r, f);
                }
                else
                {
                    if (aceso) using (SolidBrush b = new SolidBrush(Cor.Sangue)) g.FillRectangle(b, 0, Height * 0.2f, 3 * Letra.Escala, Height * 0.6f);
                    RectangleF r = new RectangleF(12 * Letra.Escala, 0, Width - 12 * Letra.Escala, Height);
                    using (SolidBrush b = new SolidBrush(aceso ? Color.White : Color.FromArgb(190, 183, 168))) g.DrawString(Text, Letra.De(false, 16), b, r, f);
                }
            }
        }
    }

    class Marca : CheckBox
    {
        public Marca()
        {
            SetStyle(ControlStyles.UserPaint | ControlStyles.AllPaintingInWmPaint | ControlStyles.OptimizedDoubleBuffer | ControlStyles.SupportsTransparentBackColor, true);
            BackColor = Color.Transparent; Cursor = Cursors.Hand;
        }
        protected override void OnPaint(PaintEventArgs e)
        {
            Graphics g = e.Graphics; float s = Letra.Escala, q = 16 * s, y = (Height - q) / 2;
            InvokePaintBackground(this, e);
            g.TextRenderingHint = TextRenderingHint.AntiAliasGridFit;
            using (Pen p = new Pen(Focused ? Color.White : Cor.Fraco, Math.Max(1, (int)s))) g.DrawRectangle(p, s, y, q, q);
            if (Checked) using (SolidBrush b = new SolidBrush(Cor.Vivo)) g.FillRectangle(b, 5 * s, y + 4 * s, q - 8 * s + 1, q - 8 * s + 1);
            using (StringFormat f = new StringFormat()) using (SolidBrush b = new SolidBrush(Cor.Papel))
            {
                f.LineAlignment = StringAlignment.Center;
                g.DrawString(Text, Letra.De(false, 16), b, new RectangleF(26 * s, 0, Width - 26 * s, Height), f);
            }
        }
    }

    class Janela : Form
    {
        enum Tela { Procurando, Instalar, Novidade, EmDia, Codigo, Trabalho, Pronto, Erro, Tirar, Tirado }

        readonly Obra _o; readonly bool _pedida;
        Tela _t, _antes; string _titulo = "", _texto = "", _aviso = "";
        Novidade _nova; Manifesto _m; string _codigo; string _peso = "";
        Andamento _and = new Andamento(); readonly object _trava = new object();
        Action _depoisDoErro;
        readonly Botao _b1 = new Botao(), _b2 = new Botao(), _b3 = new Botao(), _x = new Botao();
        readonly TextBox _campo = new TextBox(); readonly Marca _marca = new Marca();
        readonly System.Windows.Forms.Timer _rel = new System.Windows.Forms.Timer();
        Action _f1, _f2, _f3; Image _logo, _fundo; bool _fechando, _ocupado;
        readonly float _e;

        const int L = 760, A = 480, M = 46;
        int P(float v) { return (int)Math.Round(v * _e); }

        protected override CreateParams CreateParams { get { CreateParams c = base.CreateParams; c.ClassStyle |= 0x20000; c.Style |= 0x20000; return c; } }     // sombra e minimizar pela barra

        public Janela(Obra o, bool procurar, bool tirar, int escala)
        {
            _o = o; _pedida = procurar;
            using (Graphics g = Graphics.FromHwnd(IntPtr.Zero)) _e = escala > 0 ? escala / 100f : Math.Max(1f, g.DpiX / 96f);
            Rectangle tela = Screen.PrimaryScreen.WorkingArea;
            _e = Math.Min(_e, Math.Min(tela.Width / (float)L, tela.Height / (float)A));
            Letra.Escala = _e; Letra.Abrir();
            AutoScaleMode = AutoScaleMode.None;
            FormBorderStyle = FormBorderStyle.None;
            StartPosition = FormStartPosition.CenterScreen;
            ClientSize = new Size(P(L), P(A));
            BackColor = Cor.Fundo; DoubleBuffered = true; Text = "Chumbo Grosso"; KeyPreview = true;
            try { Icon = Icon.ExtractAssociatedIcon(Programa.Eu); } catch (Exception) { }
            using (Stream s = Letra.Recurso("titulo.png")) using (Image i = Image.FromStream(s)) _logo = Encolhe(i, P(276), P(276f * i.Height / i.Width));
            using (Stream s = Letra.Recurso("fundo.jpg")) using (Image i = Image.FromStream(s)) _fundo = Encolhe(i, P(L), P(A));

            _x.Text = "X"; _x.SetBounds(P(L - 46), P(12), P(34), P(28)); _x.Click += delegate { Close(); }; _x.TabStop = false; _x.AccessibleName = "Fechar";
            _b1.Click += delegate { if (_f1 != null) _f1(); };
            _b2.Click += delegate { if (_f2 != null) _f2(); };
            _b3.Click += delegate { if (_f3 != null) _f3(); };
            _campo.BorderStyle = BorderStyle.None; _campo.BackColor = Color.FromArgb(22, 22, 23); _campo.ForeColor = Cor.Papel; _campo.Font = new Font("Consolas", 21 * _e, GraphicsUnit.Pixel);      // caixa de texto do Windows nao enxerga letra carregada da memoria
            _campo.CharacterCasing = CharacterCasing.Upper; _campo.MaxLength = 60; _campo.SetBounds(P(M + 10), P(324), P(430), P(28)); _campo.AccessibleName = "Código";
            _marca.Text = "Apagar também as partidas salvas e os ajustes";
            _marca.SetBounds(P(M), P(300), P(560), P(30));
            Controls.AddRange(new Control[] { _campo, _marca, _b1, _b2, _b3, _x });
            _rel.Interval = 120; _rel.Tick += delegate { if (_t == Tela.Trabalho || _t == Tela.Procurando) Invalidate(new Rectangle(0, P(230), P(L), P(A - 230))); };
            _rel.Start();
            _o.Conta = delegate(Andamento a) { lock (_trava) _and = a; };
            if (tirar) MostraTirar(); else Procurar();
        }

        static Bitmap Encolhe(Image i, int l, int a)
        {
            Bitmap b = new Bitmap(l, a, System.Drawing.Imaging.PixelFormat.Format32bppPArgb);
            using (Graphics g = Graphics.FromImage(b)) { g.InterpolationMode = InterpolationMode.HighQualityBicubic; g.PixelOffsetMode = PixelOffsetMode.HighQuality; g.DrawImage(i, new Rectangle(0, 0, l, a)); }
            return b;
        }

        // ---------------------------------------------------------------- telas

        void Mostra(Tela t, string titulo, string texto, string b1, Action f1, string b2, Action f2, string b3, Action f3)
        {
            _t = t; _titulo = titulo; _texto = texto; _f1 = f1; _f2 = f2; _f3 = f3;
            _campo.Visible = t == Tela.Codigo; _marca.Visible = t == Tela.Tirar;
            int x = M, y = 400;
            Poe(_b1, b1, true, ref x, y); Poe(_b2, b2, false, ref x, y); Poe(_b3, b3, false, ref x, y);
            if (t == Tela.Codigo) _campo.Focus(); else if (b1 != null) _b1.Focus(); else if (b2 != null) _b2.Focus();
            Invalidate();
        }

        void Poe(Botao b, string t, bool principal, ref int x, int y)
        {
            b.Visible = t != null;
            if (t == null) return;
            b.Principal = principal; b.Text = t;
            float w;
            using (Graphics g = CreateGraphics()) w = g.MeasureString(principal ? t.ToUpper() : t, Letra.De(principal, principal ? 25 : 16)).Width / _e;
            int l = principal ? Math.Max(168, (int)w + 56) : (int)w + 24;
            b.SetBounds(P(x), P(y), P(l), P(46));
            x += l + 22;
            b.Invalidate();
        }

        void Procurar()
        {
            _aviso = ""; _m = null; _nova = null;
            Mostra(Tela.Procurando, "", Programa.Instalado ? "Procurando versão nova" : "Falando com o GitHub", null, null, null, null, null, null);
            bool rapido = Programa.Instalado && !_pedida;
            Novidade n = null; Manifesto m = null; Falha erro = null;
            int fim = 0;                        // quem chegar primeiro decide: a resposta ou o relogio
            Action chegou = delegate { if (Interlocked.Exchange(ref fim, 1) == 0) Na(delegate { Achou(n, m, erro); }); };
            Solta(delegate
            {
                try { n = Programa.Rede.Procurar(rapido ? 3000 : 15000); if (!Programa.Instalado) m = Programa.Rede.BaixarManifesto(n.Tag); }
                catch (Falha f) { erro = f; }
                catch (Exception e) { erro = new Falha("Não consegui procurar a versão nova.", e); }
                chegou();
            });
            if (rapido) Solta(delegate { Thread.Sleep(3000); if (Interlocked.Exchange(ref fim, 1) == 0) Na(delegate { Achou(null, null, new Falha("demorou")); }); });
        }

        void Achou(Novidade n, Manifesto m, Falha erro)
        {
            _nova = n; _m = m;
            Manifesto tem = _o.Instalado();
            if (tem != null)
            {
                bool nova = n != null && Util.Compara(n.Versao, tem.Versao) > 0;
                if (nova) { MostraNovidade(); return; }
                if (!_pedida) { Jogar(); return; }
                if (erro != null) MostraErro(erro.Message, Procurar); else { _m = tem; MostraEmDia(); }
                return;
            }
            if (erro != null) { MostraErro(erro.Message, Procurar); return; }
            MostraInstalar();
        }

        string BotaoCodigo(Manifesto m) { return m == null || m.Rostos == null || _codigo != null || Sistema.LerCodigo() != null && _o.AvisoRostos == null ? null : "Tenho um código"; }

        void MostraInstalar()
        {
            long baixa = _o.QuantoBaixa(_m, _codigo != null);
            Mostra(Tela.Instalar, "Versão " + _m.Versao, "Goiânia, dezembro de 1994. Chove, e o Tonho está fechando o bar.\n\nVai baixar " + Util.Tamanho(baixa) + ". Depois disso, só o que mudar de uma versão pra outra.",
                "Instalar", Trabalhar, BotaoCodigo(_m), PedirCodigo, null, null);
        }

        void MostraNovidade()
        {
            _peso = "";
            Mostra(Tela.Novidade, "Saiu a versão " + _nova.Versao, Notas(_nova.Notas), "Atualizar", Trabalhar, "Jogar assim mesmo", Jogar, null, null);
            Novidade n = _nova;
            Solta(delegate
            {
                try
                {
                    Manifesto m = Programa.Rede.BaixarManifesto(n.Tag);
                    string peso = m.Formato > Manifesto.FORMATO ? "" : Util.Tamanho(_o.QuantoBaixa(m, Sistema.LerCodigo() != null)) + " pra baixar";
                    Na(delegate { _m = m; _peso = peso; if (_t == Tela.Novidade) { Mostra(Tela.Novidade, _titulo, _texto, "Atualizar", Trabalhar, "Jogar assim mesmo", Jogar, BotaoCodigo(m), PedirCodigo); } });
                }
                catch (Exception) { }           // ao clicar em Atualizar tenta de novo e ai mostra o erro
            });
        }

        void MostraEmDia()
        {
            Mostra(Tela.EmDia, "Você está em dia", "A versão " + _m.Versao + " é a mais nova que tem." + (_o.TemRostos() ? "\nOs rostos da turma estão instalados." : ""), "Jogar", Jogar, _o.TemRostos() ? null : BotaoCodigo(_m), PedirCodigo, null, null);
        }

        // Tinha gente passando batido pelo botao e jogando com boneco generico: agora ele pergunta uma vez, sozinho
        bool _perguntou, _segue;
        bool FaltaPerguntar() { return !_perguntou && !_o.TemRostos() && BotaoCodigo(_m) != null; }

        void PedirCodigo()
        {
            _segue = false; _antes = _t; TelaDoCodigo("Voltar");
        }

        void TelaDoCodigo(string sai)
        {
            _perguntou = true; _aviso = ""; _campo.Text = "";
            Mostra(Tela.Codigo, "Os rostos da turma", "O Gustavo mandou um código? Cole aqui.\nSem ele, entra um boneco qualquer no lugar do Guto, da Celine e do resto da turma.", "Confirmar", ConferirCodigo, sai, VoltarDoCodigo, null, null);
        }

        void VoltarDoCodigo()
        {
            _aviso = "";
            if (_segue) { _segue = false; Trabalhar(); return; }
            if (_antes == Tela.Instalar) MostraInstalar(); else if (_antes == Tela.Novidade) MostraNovidade(); else if (_antes == Tela.Pronto) MostraPronto(); else MostraEmDia();
        }

        void ConferirCodigo()
        {
            string c = _campo.Text.Trim();
            if (Cofre.Arruma(c).Length < 8) { _aviso = "O código é maior que isso. Copie ele inteiro."; Invalidate(); return; }
            if (_ocupado) return;
            _ocupado = true; _b1.Enabled = false; _aviso = "Conferindo..."; Invalidate();
            Manifesto m = _m;
            Solta(delegate
            {
                bool ok = Cofre.Serve(Cofre.Chave(c, m.Sal, m.Iteracoes), m.Prova);
                Na(delegate
                {
                    _ocupado = false; _b1.Enabled = true;
                    if (!ok) { _aviso = "Esse código não confere. Veja se copiou inteiro."; Invalidate(); return; }
                    _codigo = c; _aviso = ""; _o.AvisoRostos = null;
                    try { Sistema.GuardarCodigo(c); } catch (Exception) { }
                    Manifesto tem = _o.Instalado();
                    if (tem != null && tem.Tag == m.Tag) Roda(delegate { _o.PorRostos(c); }, ConferirCodigo);
                    else VoltarDoCodigo();
                });
            });
        }

        void Trabalhar()
        {
            if (FaltaPerguntar()) { _segue = true; _antes = _t; TelaDoCodigo("Não tenho"); return; }
            Roda(delegate { if (!Servico.Atualizar(_o, _m, _codigo)) Na(FecharDeVez); }, Trabalhar);
        }

        void Roda(Action faz, Action deNovo)
        {
            lock (_trava) _and = new Andamento();
            _o.Parar = false; _ocupado = true;
            Mostra(Tela.Trabalho, "", "", null, null, "Cancelar", delegate { _b2.Enabled = false; _o.Cancelar(); }, null, null);
            Solta(delegate
            {
                Action fim;
                try { faz(); fim = MostraPronto; }
                catch (Cancelado) { fim = delegate { _aviso = "Parou aqui. O que já baixou fica guardado."; if (Programa.Instalado) { if (_nova != null && _m != null && _o.Instalado().Tag != _m.Tag) MostraNovidade(); else { _m = _o.Instalado(); MostraEmDia(); } } else MostraInstalar(); }; }
                catch (Falha f) { if (_o.Parar) fim = delegate { Procurar(); }; else fim = delegate { MostraErro(f.Message, deNovo); }; }
                catch (UnauthorizedAccessException) { fim = delegate { MostraErro("O Windows não deixou mexer na pasta do jogo. Se o jogo estiver aberto, feche. O antivírus também pode estar segurando.", deNovo); }; }
                catch (Exception e) { string t = e.Message; fim = delegate { MostraErro("Deu um erro que eu não esperava: " + t, deNovo); }; }
                Na(delegate { _ocupado = false; _b2.Enabled = true; if (_fechando) FecharDeVez(); else fim(); });
            });
        }

        void MostraPronto()
        {
            _aviso = _o.AvisoRostos ?? "";
            _m = _o.Instalado();
            if (_m == null) return;
            if (FaltaPerguntar()) { _segue = false; _antes = Tela.Pronto; TelaDoCodigo("Não tenho"); return; }
            Mostra(Tela.Pronto, "Pronto", "Versão " + _m.Versao + " instalada." + (_o.TemRostos() ? " Os rostos da turma também." : "") + "\n\nO atalho está na área de trabalho e no menu Iniciar. Quando sair versão nova, ele avisa.", "Jogar", Jogar, _o.TemRostos() ? null : BotaoCodigo(_m), PedirCodigo, null, null);
        }

        void MostraErro(string t, Action deNovo)
        {
            _depoisDoErro = deNovo; _aviso = "";
            Mostra(Tela.Erro, "Não deu certo", t, "Tentar de novo", delegate { _depoisDoErro(); }, Programa.Instalado ? "Jogar assim mesmo" : "Fechar", Programa.Instalado ? (Action)Jogar : FecharDeVez, null, null);
        }

        void Jogar()
        {
            Mostra(Tela.Procurando, "", "Abrindo o jogo", null, null, null, null, null, null);
            Solta(delegate
            {
                try
                {
                    Process p = Servico.Jogar(_o);
                    try { p.WaitForInputIdle(8000); } catch (Exception) { }
                    Thread.Sleep(600);
                    Na(FecharDeVez);
                }
                catch (Falha f) { Na(delegate { MostraErro(f.Message, Consertar); }); }
            });
        }

        /// Falta arquivo na pasta do jogo: monta de novo a versao publicada, aproveitando o que sobrou
        void Consertar() { _m = null; Trabalhar(); }

        void MostraTirar()
        {
            Mostra(Tela.Tirar, "Desinstalar", "Tirar o Chumbo Grosso deste computador?", "Desinstalar", delegate
            {
                bool p = _marca.Checked; _ocupado = true;
                Mostra(Tela.Procurando, "", "Apagando", null, null, null, null, null, null);
                Solta(delegate
                {
                    Action fim;
                    try { Sistema.Desinstalar(Programa.Raiz, p); fim = delegate { Mostra(Tela.Tirado, "Pronto", "O jogo saiu do computador." + (p ? "" : " As partidas salvas ficaram guardadas."), "Fechar", FecharDeVez, null, null, null, null); }; }
                    catch (Exception e) { string t = e is Falha ? e.Message : "Não consegui apagar tudo: " + e.Message; fim = delegate { Programa.Instalado = false; MostraErro(t, MostraTirar); }; }
                    Na(delegate { _ocupado = false; fim(); });
                });
            }, "Deixar como está", FecharDeVez, null, null);
        }

        /// O texto do release sem os sinais de markdown e sem o recado pra quem baixa pelo site
        static string Notas(string t)
        {
            t = (t ?? "").Replace("\r", "");
            int i = t.IndexOf("\nPra jogar:");
            if (i >= 0) t = t.Substring(0, i);
            t = Regex.Replace(t, @"^\s*#.*$", "", RegexOptions.Multiline);
            t = Regex.Replace(t, @"^\s*[-*]\s+", "", RegexOptions.Multiline).Replace("**", "").Replace("`", "");
            return Regex.Replace(t, @"\n{2,}", "\n").Trim();
        }

        // ---------------------------------------------------------------- miolo

        void Solta(ThreadStart f) { Thread t = new Thread(f); t.IsBackground = true; t.Start(); }
        void Na(Action f)
        {
            // a resposta pode chegar antes de a janela existir
            while (!IsHandleCreated && !IsDisposed) Thread.Sleep(15);
            try { BeginInvoke(f); } catch (InvalidOperationException) { }
        }
        void FecharDeVez() { _ocupado = false; Close(); }

        protected override void OnFormClosing(FormClosingEventArgs e)
        {
            if (_ocupado && _t == Tela.Trabalho && e.CloseReason == CloseReason.UserClosing) { e.Cancel = true; _fechando = true; _b2.Enabled = false; _o.Cancelar(); }
            base.OnFormClosing(e);
        }
        protected override void OnKeyDown(KeyEventArgs e)
        {
            if (e.KeyCode == Keys.Enter && _t == Tela.Codigo && _campo.Focused) { e.SuppressKeyPress = true; ConferirCodigo(); }
            else if (e.KeyCode == Keys.Escape) { if (_t == Tela.Codigo) VoltarDoCodigo(); else if (_t != Tela.Trabalho) Close(); }
            base.OnKeyDown(e);
        }

        [DllImport("user32.dll")] static extern bool ReleaseCapture();
        [DllImport("user32.dll")] static extern IntPtr SendMessage(IntPtr h, int m, IntPtr w, IntPtr l);
        protected override void OnMouseDown(MouseEventArgs e)
        {
            // sem moldura, arrasta por qualquer canto vazio
            if (e.Button == MouseButtons.Left && Programa.NoWindows) { ReleaseCapture(); SendMessage(Handle, 0xA1, (IntPtr)2, IntPtr.Zero); }
            base.OnMouseDown(e);
        }

        /// Quebra na mao, porque o Windows nao deixa escolher o espaco entre as linhas. Se nao couber, termina em reticencias
        void Paragrafo(Graphics g, string t, float tam, Color c, float y, float l, int max)
        {
            List<string> linhas = new List<string>();
            foreach (string par in t.Split('\n'))
            {
                string s = "";
                foreach (string w in par.Split(' '))
                {
                    string k = s == "" ? w : s + " " + w;
                    if (s != "" && g.MeasureString(k, Letra.De(false, tam), int.MaxValue, StringFormat.GenericTypographic).Width > l * _e) { linhas.Add(s); s = w; } else s = k;
                }
                linhas.Add(s);
            }
            for (int i = 0; i < linhas.Count && i < max; i++, y += linhas[i - 1] == "" ? 10 : tam * 1.42f)
                Escreve(g, i == max - 1 && linhas.Count > max ? linhas[i].TrimEnd('.', ',') + "..." : linhas[i], false, tam, c, M, y, L - M, 40);
        }

        void Escreve(Graphics g, string t, bool titulo, float tam, Color c, float x, float y, float l, float a)
        {
            using (SolidBrush b = new SolidBrush(c))
            using (StringFormat f = new StringFormat(StringFormat.GenericTypographic))
            {
                f.Trimming = StringTrimming.EllipsisWord; f.FormatFlags |= StringFormatFlags.LineLimit;
                g.DrawString(t, Letra.De(titulo, tam), b, new RectangleF(x * _e, y * _e, l * _e, a * _e), f);
            }
        }

        protected override void OnPaint(PaintEventArgs e)
        {
            Graphics g = e.Graphics;
            g.DrawImageUnscaled(_fundo, 0, 0);
            g.TextRenderingHint = TextRenderingHint.AntiAliasGridFit;
            g.DrawImageUnscaled(_logo, P(M - 2), P(38));
            if (_t == Tela.Trabalho) PintaAndamento(g);
            else if (_t == Tela.Procurando)
                Escreve(g, _texto + new string('.', 1 + (Environment.TickCount / 400 & 0x7fffffff) % 3), false, 17, Cor.Papel, M, 262, 600, 40);
            else
            {
                Escreve(g, _titulo.ToUpper(), true, 34, Cor.Papel, M, 214, 660, 60);
                Paragrafo(g, _texto, 16, Color.FromArgb(200, 193, 177), 260, 650, 5);
                if (_t == Tela.Codigo)
                {
                    using (SolidBrush b = new SolidBrush(_campo.BackColor)) g.FillRectangle(b, P(M), P(316), P(450), P(40));
                    _campo.Top = P(324);
                    using (SolidBrush b = new SolidBrush(Cor.Fraco)) g.FillRectangle(b, P(M), P(356), P(450), Math.Max(1, P(1)));
                }
                if (_aviso != "") Escreve(g, _aviso, false, 15, Color.FromArgb(214, 160, 110), M, 370, 660, 30);
                else if (_t == Tela.Novidade && _peso != "") Escreve(g, _peso, false, 15, Cor.Fraco, M, 374, 500, 30);
            }
            if (_t != Tela.Trabalho) Escreve(g, "instalador " + Programa.VERSAO, false, 11, Color.FromArgb(84, 82, 78), 638, 456, 110, 16);
        }

        void PintaAndamento(Graphics g)
        {
            Andamento a;
            lock (_trava) a = _and;
            double q = a.Total > 0 ? Math.Min(1, a.Feito / (double)a.Total) : 0;
            string fase = a.Fase == "" ? "Preparando" : a.Fase;
            if (!_b2.Enabled) fase = "Parando";
            Escreve(g, fase, false, 18, Cor.Papel, M, 268, 520, 26);
            if (a.Total > 0) Escreve(g, ((int)(q * 100)) + "%", true, 40, Cor.Papel, L - M - 78, 252, 90, 70);
            using (SolidBrush b = new SolidBrush(Cor.Trilho)) g.FillRectangle(b, P(M), P(304), P(L - 2 * M), P(6));
            using (SolidBrush b = new SolidBrush(Cor.Vivo))
            {
                if (a.Total > 0) g.FillRectangle(b, P(M), P(304), (int)(P(L - 2 * M) * q), P(6));
                else
                {
                    // sem conta pra mostrar: um pedaco de barra que passeia
                    int w = P(L - 2 * M), p = w / 5, x = (int)((Environment.TickCount & 0x7fffffff) / 1600.0 % 1.0 * (w + p)) - p;
                    int de = Math.Max(0, x), ate = Math.Min(w, x + p);
                    if (ate > de) g.FillRectangle(b, P(M) + de, P(304), ate - de, P(6));
                }
            }
            if (!a.Baixando) return;
            string t = Util.Tamanho(a.Feito) + " de " + Util.Tamanho(a.Total);
            if (a.PorSegundo > 0) t += "     " + (a.PorSegundo / 1e6).ToString(a.PorSegundo < 1e7 ? "0.0" : "0", System.Globalization.CultureInfo.GetCultureInfo("pt-BR")) + " MB/s";
            Escreve(g, t, false, 15, Cor.Fraco, M, 322, 420, 22);
            if (a.Falta >= 0) { string f = a.Falta < 60 ? "Falta menos de um minuto" : "Falta" + (a.Falta > 60 ? "m " : " ") + Util.Tempo(a.Falta); Escreve(g, f, false, 15, Cor.Fraco, M, 346, 420, 22); }
        }
    }
}
