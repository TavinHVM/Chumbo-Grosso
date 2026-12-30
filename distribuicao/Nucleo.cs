// Chumbo Grosso: o que baixa, confere, monta e troca de versao. Nada de janela aqui, pra dar pra testar sozinho.
// Tem que compilar no csc que ja vem no Windows (.NET Framework 4, C# 5).
using System;
using System.Collections;
using System.Collections.Generic;
using System.Diagnostics;
using System.Globalization;
using System.IO;
using System.IO.Compression;
using System.Net;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;
using System.Threading;
using System.Web.Script.Serialization;

namespace ChumboGrosso
{
    /// Erro com texto pronto pra mostrar pra quem joga
    public class Falha : Exception
    {
        public Falha(string t) : base(t) { }
        public Falha(string t, Exception dentro) : base(t, dentro) { }
    }

    public class Cancelado : Exception { }

    public class Pedaco
    {
        public string Sha; public int Tam; public int Bloco; public long Pos; public int TamNoBloco;
        public long NoArquivo;      // onde ele cai no arquivo montado
    }

    public class Arquivo
    {
        public string Nome; public long Tam; public string Sha;
        public List<Pedaco> Pedacos = new List<Pedaco>();
    }

    public class Bloco { public string Tag; public string Nome; public long Tam; }

    public class Manifesto
    {
        public const int FORMATO = 1;
        public int Formato; public string Versao; public string Tag; public string Data; public string Notas; public string Exe;
        public List<Bloco> Blocos = new List<Bloco>();
        public List<Arquivo> Arquivos = new List<Arquivo>();
        public Arquivo Rostos;              // o pacote cifrado; nulo quando a versao nao tem
        public long RostosTam; public byte[] Sal; public int Iteracoes; public string Prova;
        public string InstaladorVersao; public string InstaladorNome; public string InstaladorSha; public long InstaladorTam;
        public string Texto;                // o json como veio

        static readonly Regex NOME = new Regex(@"^[A-Za-z0-9][A-Za-z0-9 ._-]{0,80}$");
        static readonly Regex SHA = new Regex(@"^[0-9a-f]{64}$");
        static readonly Regex TAG = new Regex(@"^v\d{1,5}\.\d{1,5}\.\d{1,5}$");

        static object Campo(IDictionary d, string k)
        {
            if (d == null || !d.Contains(k) || d[k] == null) throw new Falha("O arquivo de versão veio incompleto (" + k + ").");
            return d[k];
        }
        static string S(IDictionary d, string k) { return Convert.ToString(Campo(d, k), CultureInfo.InvariantCulture); }
        static long N(IDictionary d, string k) { return Convert.ToInt64(Campo(d, k), CultureInfo.InvariantCulture); }
        static string Casa(Regex r, string v, string oque)
        {
            if (v == null || !r.IsMatch(v) || v.Contains("..") || v.EndsWith(".") || v.EndsWith(" ")) throw new Falha("O arquivo de versão tem um valor estranho (" + oque + ").");
            return v;
        }

        public static Manifesto Ler(string json)
        {
            try { return Montar(json); }
            catch (Falha) { throw; }
            catch (Exception e) { throw new Falha("Não consegui entender o arquivo de versão.", e); }
        }

        static Manifesto Montar(string json)
        {
            JavaScriptSerializer j = new JavaScriptSerializer();
            j.MaxJsonLength = int.MaxValue;
            IDictionary d = (IDictionary)j.DeserializeObject(json);
            Manifesto m = new Manifesto();
            m.Texto = json;
            m.Formato = (int)N(d, "formato");
            m.Versao = S(d, "versao");
            m.Tag = Casa(TAG, S(d, "tag"), "tag");
            Casa(TAG, "v" + m.Versao, "versao");
            m.Data = S(d, "data");
            m.Notas = S(d, "notas");
            IDictionary ins = (IDictionary)Campo(d, "instalador");
            m.InstaladorVersao = S(ins, "versao");
            Casa(TAG, "v" + m.InstaladorVersao, "instalador");
            m.InstaladorNome = Casa(NOME, S(ins, "nome"), "instalador");
            m.InstaladorSha = Casa(SHA, S(ins, "sha256"), "instalador");
            m.InstaladorTam = N(ins, "tamanho");
            if (m.Formato > FORMATO) return m;      // so da pra trocar o instalador; o resto pode ter mudado de jeito
            m.Exe = Casa(NOME, S(d, "exe"), "exe");
            foreach (object o in (IEnumerable)Campo(d, "blocos"))
            {
                IDictionary b = (IDictionary)o;
                Bloco x = new Bloco();
                x.Tag = Casa(TAG, S(b, "tag"), "bloco");
                x.Nome = Casa(NOME, S(b, "nome"), "bloco");
                x.Tam = N(b, "tamanho");
                m.Blocos.Add(x);
            }
            bool temExe = false;
            HashSet<string> nomes = new HashSet<string>(StringComparer.OrdinalIgnoreCase);
            foreach (object o in (IEnumerable)Campo(d, "arquivos"))
            {
                Arquivo a = m.LerArquivo((IDictionary)o);
                if (!nomes.Add(a.Nome)) throw new Falha("O arquivo de versão repete um nome.");
                if (a.Nome == m.Exe) temExe = true;
                m.Arquivos.Add(a);
            }
            if (!temExe) throw new Falha("Esta versão veio sem o jogo dentro.");
            if (d.Contains("rostos") && d["rostos"] != null)
            {
                IDictionary r = (IDictionary)d["rostos"];
                m.Rostos = m.LerArquivo(r);
                m.RostosTam = N(r, "tamanho_aberto");
                m.Sal = Convert.FromBase64String(S(r, "sal"));
                m.Iteracoes = (int)N(r, "iteracoes");
                m.Prova = S(r, "prova");
                if (m.Sal.Length < 16 || m.Iteracoes < 1000 || m.Iteracoes > 20000000 || m.RostosTam < 0) throw new Falha("O pacote dos rostos veio com medida errada.");
            }
            return m;
        }

        Arquivo LerArquivo(IDictionary d)
        {
            Arquivo a = new Arquivo();
            a.Nome = Casa(NOME, S(d, "nome"), "arquivo");
            a.Tam = N(d, "tamanho");
            a.Sha = Casa(SHA, S(d, "sha256"), "arquivo");
            long pos = 0;
            foreach (object o in (IEnumerable)Campo(d, "pedacos"))
            {
                IList v = (IList)o;
                Pedaco p = new Pedaco();
                p.Sha = Casa(SHA, Convert.ToString(v[0]), "pedaço");
                p.Tam = Convert.ToInt32(v[1]);
                p.Bloco = Convert.ToInt32(v[2]);
                p.Pos = Convert.ToInt64(v[3]);
                p.TamNoBloco = Convert.ToInt32(v[4]);
                p.NoArquivo = pos;
                if (p.Tam <= 0 || p.Tam > 64 << 20 || p.TamNoBloco <= 0 || p.TamNoBloco > p.Tam || p.Bloco < 0 || p.Bloco >= Blocos.Count
                    || p.Pos < 0 || p.Pos + p.TamNoBloco > Blocos[p.Bloco].Tam) throw new Falha("O arquivo de versão tem um pedaço fora do lugar.");
                pos += p.Tam;
                a.Pedacos.Add(p);
            }
            if (pos != a.Tam) throw new Falha("O arquivo de versão não fecha a conta (" + a.Nome + ").");
            return a;
        }
    }

    public class Novidade { public string Tag; public string Versao; public string Notas; }

    public static class Util
    {
        public static int Compara(string a, string b)
        {
            int[] x = Partes(a), y = Partes(b);
            for (int i = 0; i < 3; i++) if (x[i] != y[i]) return x[i] < y[i] ? -1 : 1;
            return 0;
        }
        static int[] Partes(string v)
        {
            int[] r = new int[3];
            string[] p = (v ?? "").TrimStart('v').Split('.');
            for (int i = 0; i < 3 && i < p.Length; i++) int.TryParse(p[i], out r[i]);
            return r;
        }
        public static string Hex(byte[] b)
        {
            StringBuilder s = new StringBuilder(b.Length * 2);
            foreach (byte x in b) s.Append(x.ToString("x2"));
            return s.ToString();
        }
        /// O SHA-256 do proprio Windows, bem mais rapido que o do .NET
        public static HashAlgorithm Sha()
        {
            try { return new SHA256CryptoServiceProvider(); }
            catch (Exception) { return SHA256.Create(); }
        }
        public static string ShaDe(byte[] b, int n) { using (HashAlgorithm h = Sha()) return Hex(h.ComputeHash(b, 0, n)); }
        public static string Tamanho(long b)
        {
            CultureInfo br = CultureInfo.GetCultureInfo("pt-BR");
            if (b >= 1000000000L) return (b / 1e9).ToString("0.0", br) + " GB";
            if (b >= 1000000L) return (b / 1e6).ToString("0", br) + " MB";
            return Math.Max(1, b / 1000).ToString("0", br) + " KB";
        }
        public static string Tempo(double s)
        {
            if (s < 60) return "menos de um minuto";
            int m = (int)Math.Ceiling(s / 60.0);
            if (m < 60) return m == 1 ? "1 minuto" : m + " minutos";
            return (m / 60) + " h " + (m % 60).ToString("00") + " min";
        }
        /// O antivirus as vezes segura o arquivo por um instante
        public static void Insiste(Action faz, int vezes)
        {
            for (int i = 1; ; i++)
            {
                try { faz(); return; }
                catch (IOException) { if (i >= vezes) throw; }
                catch (UnauthorizedAccessException) { if (i >= vezes) throw; }
                Thread.Sleep(Math.Min(150 * i, 1000));
            }
        }
        public static void ApagaPasta(string p)
        {
            if (Directory.Exists(p)) Insiste(delegate { if (Directory.Exists(p)) Directory.Delete(p, true); }, 6);
        }
        public static bool DiscoCheio(Exception e)
        {
            int c = System.Runtime.InteropServices.Marshal.GetHRForException(e) & 0xFFFF;
            return e is IOException && (c == 112 || c == 39);
        }
    }

    /// Fala com o GitHub. So usa o endereco do release; os testes trocam a base por um servidor local.
    public class Rede
    {
        public const string REPO = "TavinHVM/Chumbo-Grosso";
        public string Api = "https://api.github.com";
        public string Site = "https://github.com";
        public string Agente = "ChumboGrosso-Instalador";
        volatile HttpWebRequest _agora;

        public Rede(string baseLocal)
        {
            ServicePointManager.SecurityProtocol = (SecurityProtocolType)3072;      // TLS 1.2
            ServicePointManager.Expect100Continue = false;
            ServicePointManager.DefaultConnectionLimit = 8;
            if (!string.IsNullOrEmpty(baseLocal))
            {
                Uri u;
                // so aceita o proprio computador: ninguem aponta o instalador pra outro lugar por aqui
                if (!Uri.TryCreate(baseLocal, UriKind.Absolute, out u) || !u.IsLoopback) throw new Falha("Endereço de teste inválido.");
                Api = baseLocal.TrimEnd('/') + "/api";
                Site = baseLocal.TrimEnd('/') + "/site";
            }
        }

        public string Endereco(string tag, string nome) { return Site + "/" + REPO + "/releases/download/" + tag + "/" + Uri.EscapeDataString(nome); }

        public void Abortar()
        {
            HttpWebRequest r = _agora;
            if (r != null) try { r.Abort(); } catch (Exception) { }
        }

        /// Segue o redirecionamento na mao, pra o pedido de pedaco (Range) nao se perder no caminho
        public HttpWebResponse Abrir(string url, long de, long ate, int tempo, bool api)
        {
            for (int volta = 0; volta < 6; volta++)
            {
                HttpWebRequest r = (HttpWebRequest)WebRequest.Create(url);
                r.UserAgent = Agente;
                r.AllowAutoRedirect = false;
                r.Timeout = tempo;
                r.ReadWriteTimeout = tempo;
                if (api) r.Accept = "application/vnd.github+json";
                if (de >= 0) r.AddRange(de, ate);
                _agora = r;
                HttpWebResponse resp = (HttpWebResponse)r.GetResponse();
                int c = (int)resp.StatusCode;
                if (c < 300 || c >= 400) return resp;
                string pra = resp.Headers["Location"];
                resp.Close();
                if (string.IsNullOrEmpty(pra)) throw new WebException("redirecionamento vazio");
                Uri novo = new Uri(new Uri(url), pra);
                if (url.StartsWith("https:") && novo.Scheme != "https") throw new WebException("redirecionamento sem https");
                url = novo.AbsoluteUri;
            }
            throw new WebException("redirecionamento demais");
        }

        string Texto(string url, int tempo, bool api, int teto)
        {
            using (HttpWebResponse r = Abrir(url, -1, -1, tempo, api))
            using (Stream s = r.GetResponseStream())
            using (MemoryStream m = new MemoryStream())
            {
                byte[] b = new byte[65536];
                int n;
                while ((n = s.Read(b, 0, b.Length)) > 0)
                {
                    m.Write(b, 0, n);
                    if (m.Length > teto) throw new Falha("O arquivo de versão é grande demais.");
                }
                return Encoding.UTF8.GetString(m.ToArray());
            }
        }

        static int Codigo(WebException e)
        {
            HttpWebResponse r = e.Response as HttpWebResponse;
            return r == null ? 0 : (int)r.StatusCode;
        }

        /// O release mais novo. Se a conta de pedidos do GitHub estourou (60 por hora por internet), pega o manifesto direto, que nao tem esse limite.
        public Novidade Procurar(int tempo)
        {
            try
            {
                JavaScriptSerializer j = new JavaScriptSerializer();
                j.MaxJsonLength = int.MaxValue;
                IDictionary d = j.DeserializeObject(Texto(Api + "/repos/" + REPO + "/releases/latest", tempo, true, 8 << 20)) as IDictionary;
                if (d == null || !(d["tag_name"] is string)) throw new Falha("O GitHub respondeu uma coisa que eu não entendi.");
                Novidade n = new Novidade();
                n.Tag = (string)d["tag_name"];
                n.Versao = n.Tag.TrimStart('v');
                n.Notas = (d["body"] as string) ?? "";
                if (!Regex.IsMatch(n.Tag, @"^v\d+\.\d+\.\d+$")) throw new Falha("A última publicação não é uma versão do jogo.");
                bool tem = false;
                IEnumerable partes = d["assets"] as IEnumerable;
                if (partes != null) foreach (object o in partes)
                {
                    IDictionary a = o as IDictionary;
                    if (a != null && (a["name"] as string) == "manifesto.json") tem = true;
                }
                if (!tem) throw new Falha("A versão " + n.Versao + " ainda está sendo publicada. Tente de novo daqui a pouco.");
                return n;
            }
            catch (WebException e)
            {
                int c = Codigo(e);
                if (c == 404) throw new Falha("Ainda não tem versão publicada.", e);
                if (c == 403 || c == 429 || c >= 500) return ProcurarDireto(tempo);
                throw SemRede(e);
            }
            catch (IOException e) { throw SemRede(e); }
            catch (ArgumentException e) { throw new Falha("O GitHub respondeu uma coisa que eu não entendi.", e); }
        }

        Novidade ProcurarDireto(int tempo)
        {
            try
            {
                Manifesto m = Manifesto.Ler(Texto(Site + "/" + REPO + "/releases/latest/download/manifesto.json", tempo, false, 64 << 20));
                Novidade n = new Novidade();
                n.Tag = m.Tag; n.Versao = m.Versao; n.Notas = m.Notas;
                return n;
            }
            catch (WebException e) { throw new Falha("O GitHub não está respondendo agora. Tente de novo daqui a pouco.", e); }
            catch (IOException e) { throw SemRede(e); }
        }

        static Falha SemRede(Exception e) { return new Falha("Não consegui falar com o GitHub. Veja se a internet está funcionando.", e); }

        public Manifesto BaixarManifesto(string tag)
        {
            for (int i = 1; ; i++)
            {
                try
                {
                    Manifesto m = Manifesto.Ler(Texto(Endereco(tag, "manifesto.json"), 20000, false, 64 << 20));
                    if (m.Tag != tag) throw new Falha("O arquivo de versão não é da versão certa.");
                    return m;
                }
                catch (WebException e)
                {
                    if (Codigo(e) == 404) throw new Falha("Esta versão foi publicada sem os arquivos dela. Avise o Gustavo.", e);
                    if (i >= 3) throw SemRede(e);
                }
                catch (IOException e) { if (i >= 3) throw SemRede(e); }
                Thread.Sleep(1000 * i);
            }
        }
    }

    /// AES-256-CBC com HMAC-SHA256 por cima (cifra e depois sela). Mesmo formato do ferramentas/lanca.py
    public static class Cofre
    {
        static readonly byte[] MARCA = Encoding.ASCII.GetBytes("CGROSTO1");

        /// Quem digita erra traco, espaco e maiuscula
        public static string Arruma(string codigo)
        {
            StringBuilder s = new StringBuilder();
            foreach (char c in (codigo ?? "").ToUpperInvariant())
                if (c < 128 && char.IsLetterOrDigit(c)) s.Append(c == 'O' ? '0' : c == 'I' || c == 'L' ? '1' : c);
            return s.ToString();
        }

        /// PBKDF2-HMAC-SHA256 de um bloco so (32 bytes). Escrito aqui porque o do .NET so aceita SHA-256 a partir do 4.7.2
        public static byte[] Chave(string codigo, byte[] sal, int voltas)
        {
            using (HMACSHA256 h = new HMACSHA256(Encoding.UTF8.GetBytes(Arruma(codigo))))
            {
                byte[] b = new byte[sal.Length + 4];
                Buffer.BlockCopy(sal, 0, b, 0, sal.Length);
                b[b.Length - 1] = 1;
                byte[] u = h.ComputeHash(b);
                byte[] t = (byte[])u.Clone();
                for (int i = 1; i < voltas; i++)
                {
                    u = h.ComputeHash(u);
                    for (int k = 0; k < 32; k++) t[k] ^= u[k];
                }
                return t;
            }
        }
        static byte[] Ramo(byte[] chave, string pra) { using (HMACSHA256 h = new HMACSHA256(chave)) return h.ComputeHash(Encoding.ASCII.GetBytes(pra)); }

        static bool Igual(byte[] a, byte[] b)
        {
            if (a.Length != b.Length) return false;
            int d = 0;
            for (int i = 0; i < a.Length; i++) d |= a[i] ^ b[i];
            return d == 0;
        }

        /// Confere o codigo sem precisar baixar o pacote
        public static bool Serve(byte[] chave, string prova)
        {
            return Igual(Encoding.ASCII.GetBytes(Util.Hex(Ramo(chave, "prova")).Substring(0, 32)), Encoding.ASCII.GetBytes(prova ?? ""));
        }

        /// So escreve alguma coisa depois que o selo do arquivo inteiro bateu. Devolve o sha256 do que saiu
        public static string Abrir(string cifrado, string aberto, byte[] chave, Func<bool> parar)
        {
            using (FileStream e = new FileStream(cifrado, FileMode.Open, FileAccess.Read, FileShare.Read, 1 << 20))
            {
                long miolo = e.Length - 32;
                if (miolo < MARCA.Length + 32 || (miolo - MARCA.Length) % 16 != 0) throw new Falha("O pacote dos rostos veio quebrado.");
                byte[] b = new byte[1 << 20];
                byte[] selo;
                using (HMACSHA256 h = new HMACSHA256(Ramo(chave, "selo")))
                {
                    long falta = miolo;
                    while (falta > 0)
                    {
                        if (parar != null && parar()) throw new Cancelado();
                        int n = e.Read(b, 0, (int)Math.Min(b.Length, falta));
                        if (n <= 0) throw new Falha("O pacote dos rostos veio quebrado.");
                        h.TransformBlock(b, 0, n, null, 0);
                        falta -= n;
                    }
                    h.TransformFinalBlock(b, 0, 0);
                    selo = h.Hash;
                }
                byte[] lido = new byte[32];
                Cheio(e, lido, 32);
                if (!Igual(selo, lido)) throw new Falha("O código não abre o pacote dos rostos desta versão.");
                e.Position = 0;
                byte[] marca = new byte[MARCA.Length], iv = new byte[16];
                Cheio(e, marca, marca.Length);
                Cheio(e, iv, 16);
                if (!Igual(marca, MARCA)) throw new Falha("O pacote dos rostos é de um tipo que eu não conheço.");
                using (RijndaelManaged aes = new RijndaelManaged())
                {
                    aes.KeySize = 256; aes.BlockSize = 128; aes.Mode = CipherMode.CBC; aes.Padding = PaddingMode.PKCS7;
                    aes.Key = Ramo(chave, "cifra"); aes.IV = iv;
                    using (HashAlgorithm sha = Util.Sha())
                    {
                        using (FileStream s = new FileStream(aberto, FileMode.Create, FileAccess.Write, FileShare.None, 1 << 20))
                        using (CryptoStream c = new CryptoStream(s, aes.CreateDecryptor(), CryptoStreamMode.Write))
                        {
                            long falta = miolo - MARCA.Length - 16;
                            while (falta > 0)
                            {
                                if (parar != null && parar()) throw new Cancelado();
                                int n = e.Read(b, 0, (int)Math.Min(b.Length, falta));
                                if (n <= 0) throw new Falha("O pacote dos rostos veio quebrado.");
                                c.Write(b, 0, n);
                                falta -= n;
                            }
                            c.FlushFinalBlock();
                        }
                        using (FileStream s = File.OpenRead(aberto)) return Util.Hex(sha.ComputeHash(s));
                    }
                }
            }
        }

        public static void Cheio(Stream s, byte[] b, int n)
        {
            int k = 0;
            while (k < n)
            {
                int r = s.Read(b, k, n - k);
                if (r <= 0) throw new EndOfStreamException();
                k += r;
            }
        }
    }

    public class Andamento
    {
        public string Fase = ""; public long Feito; public long Total; public double PorSegundo; public double Falta = -1;
        public bool Baixando;
    }

    /// Monta a versao nova ao lado da antiga e troca no fim
    public class Obra
    {
        public const string PASTA_JOGO = "jogo";
        public readonly string Raiz;
        public string Jogo { get { return Path.Combine(Raiz, PASTA_JOGO); } }
        public string Novo { get { return Path.Combine(Raiz, "jogo.novo"); } }
        public string Velho { get { return Path.Combine(Raiz, "jogo.velho"); } }
        readonly Rede _rede;
        public Action<Andamento> Conta;
        public volatile bool Parar;
        public long Baixado;                    // quanto veio da internet nesta rodada
        public string AvisoRostos;              // preenchido quando o codigo guardado nao serviu

        public Obra(string raiz, Rede rede) { Raiz = raiz; _rede = rede; }

        public void Cancelar() { Parar = true; _rede.Abortar(); }
        void Olha() { if (Parar) throw new Cancelado(); }

        /// Se o computador desligou no meio da troca, volta pra versao que estava inteira
        public void Recuperar()
        {
            if (!Directory.Exists(Raiz)) return;
            if (Directory.Exists(Velho))
            {
                if (Instalado() == null)
                {
                    Util.ApagaPasta(Jogo);
                    Util.Insiste(delegate { Directory.Move(Velho, Jogo); }, 6);
                }
                else try { Util.ApagaPasta(Velho); } catch (Exception) { }
            }
        }

        public Manifesto Instalado()
        {
            try
            {
                string p = Path.Combine(Jogo, "manifesto.json");
                if (!File.Exists(p)) return null;
                Manifesto m = Manifesto.Ler(File.ReadAllText(p, Encoding.UTF8));
                return m.Exe != null && File.Exists(Path.Combine(Jogo, m.Exe)) ? m : null;
            }
            catch (Exception) { return null; }
        }

        public bool TemRostos() { return File.Exists(Path.Combine(Jogo, "rostos.pck")); }

        class Origem { public string Arq; public long Pos; public int Tam; }

        static void Fontes(Dictionary<string, Origem> d, string pasta, IEnumerable<Arquivo> arqs)
        {
            foreach (Arquivo a in arqs)
            {
                string p = Path.Combine(pasta, a.Nome);
                if (!File.Exists(p) || new FileInfo(p).Length != a.Tam) continue;
                foreach (Pedaco q in a.Pedacos)
                    if (!d.ContainsKey(q.Sha)) { Origem o = new Origem(); o.Arq = p; o.Pos = q.NoArquivo; o.Tam = q.Tam; d[q.Sha] = o; }
            }
        }

        /// Quanto vai ter que baixar pra ir da versao instalada pra essa
        public long QuantoBaixa(Manifesto m, bool comRostos)
        {
            Dictionary<string, Origem> f = new Dictionary<string, Origem>();
            Manifesto tem = Instalado();
            if (tem != null) Fontes(f, Jogo, tem.Arquivos);
            HashSet<string> visto = new HashSet<string>();
            long t = 0;
            foreach (Arquivo a in m.Arquivos) foreach (Pedaco p in a.Pedacos) if (!f.ContainsKey(p.Sha) && visto.Add(p.Sha)) t += p.TamNoBloco;
            if (comRostos && m.Rostos != null && RostoGuardado(m) == null) t += m.Rostos.Tam;
            return t;
        }

        /// O pacote aberto que ja esta aqui serve pra essa versao? rostos.txt guarda de qual cifrado ele saiu e o sha dele aberto
        string[] RostoGuardado(Manifesto m)
        {
            try
            {
                string p = Path.Combine(Jogo, "rostos.txt");
                if (m.Rostos == null || !File.Exists(p) || !TemRostos()) return null;
                string[] l = File.ReadAllLines(p);
                return l.Length >= 2 && l[0] == m.Rostos.Sha ? l : null;
            }
            catch (IOException) { return null; }
        }

        /// Instala ou atualiza. codigo pode ser nulo: ai o jogo vai com os rostos genericos
        public void Montar(Manifesto m, string codigo)
        {
            if (m.Formato > Manifesto.FORMATO) throw new Falha("Esta versão precisa de um instalador mais novo.");
            AvisoRostos = null;
            Baixado = 0;
            Directory.CreateDirectory(Raiz);
            Recuperar();

            byte[] chave = null;
            string[] guardado = null;
            if (m.Rostos != null && !string.IsNullOrEmpty(codigo))
            {
                Diz("Conferindo o código", 0, 0);
                chave = Cofre.Chave(codigo, m.Sal, m.Iteracoes);
                if (!Cofre.Serve(chave, m.Prova)) { chave = null; AvisoRostos = "O código dos rostos mudou. Peça o novo pro Gustavo."; }
                else guardado = RostoGuardado(m);
            }

            // sobra de um download interrompido: aproveita se for da mesma versao
            string selo = Path.Combine(Novo, "de.txt");
            string de = Util.ShaDe(Encoding.UTF8.GetBytes(m.Texto), Encoding.UTF8.GetByteCount(m.Texto));
            if (Directory.Exists(Novo) && (!File.Exists(selo) || File.ReadAllText(selo) != de)) Util.ApagaPasta(Novo);
            Directory.CreateDirectory(Novo);
            File.WriteAllText(selo, de);

            Dictionary<string, Origem> fontes = new Dictionary<string, Origem>();
            Manifesto tem = Instalado();
            if (tem != null) Fontes(fontes, Jogo, tem.Arquivos);

            List<Arquivo> quer = new List<Arquivo>(m.Arquivos);
            string aberto = Path.Combine(Novo, "rostos.pck");
            bool abrir = chave != null && guardado == null && !File.Exists(aberto);
            if (abrir) quer.Add(m.Rostos);
            Juntar(m, quer, Novo, fontes, chave != null ? m.RostosTam : 0);

            if (abrir)
            {
                Diz("Abrindo os rostos", 0, 0);
                string cif = Path.Combine(Novo, m.Rostos.Nome), t = aberto + ".tmp";
                string sha = Cofre.Abrir(cif, t, chave, delegate { return Parar; });
                File.WriteAllLines(Path.Combine(Novo, "rostos.txt"), new string[] { m.Rostos.Sha, sha });
                if (File.Exists(aberto)) File.Delete(aberto);
                File.Move(t, aberto);
                File.Delete(cif);
            }
            else if (guardado != null)
            {
                string t = aberto + ".tmp";
                File.Copy(Path.Combine(Jogo, "rostos.pck"), t, true);
                using (HashAlgorithm h = Util.Sha()) using (FileStream s = File.OpenRead(t))
                    if (Util.Hex(h.ComputeHash(s)) != guardado[1]) throw new Falha("O pacote dos rostos instalado está estragado. Ponha o código de novo.");
                File.WriteAllLines(Path.Combine(Novo, "rostos.txt"), guardado);
                if (File.Exists(aberto)) File.Delete(aberto);
                File.Move(t, aberto);
            }
            Olha();
            foreach (string sobra in Directory.GetFiles(Novo, "*.feito")) File.Delete(sobra);
            File.Delete(selo);
            File.WriteAllText(Path.Combine(Novo, "manifesto.json"), m.Texto, new UTF8Encoding(false));
            Trocar();
        }

        /// Duas renomeacoes. Se a segunda falhar, desfaz a primeira: a versao antiga nunca fica pela metade
        void Trocar()
        {
            Diz("Trocando de versão", 0, 0);
            Util.ApagaPasta(Velho);
            bool tinha = Directory.Exists(Jogo);
            if (tinha)
            {
                try { Util.Insiste(delegate { Directory.Move(Jogo, Velho); }, 15); }
                catch (Exception e)
                {
                    GuardaPronto();
                    throw new Falha("O jogo está aberto. Feche ele e clique de novo.", e);
                }
            }
            try { Util.Insiste(delegate { Directory.Move(Novo, Jogo); }, 10); }
            catch (Exception e)
            {
                if (tinha) Util.Insiste(delegate { if (!Directory.Exists(Jogo)) Directory.Move(Velho, Jogo); }, 20);
                GuardaPronto();
                throw new Falha("Não consegui trocar os arquivos. A versão antiga continua funcionando. Tente de novo.", e);
            }
            try { Util.ApagaPasta(Velho); } catch (Exception) { }       // fica pra proxima abertura
        }

        /// A troca falhou com tudo pronto: refaz a marca pra a proxima tentativa nao baixar de novo
        void GuardaPronto()
        {
            try
            {
                string p = Path.Combine(Novo, "manifesto.json");
                string t = File.ReadAllText(p, Encoding.UTF8);
                Manifesto m = Manifesto.Ler(t);
                foreach (Arquivo a in m.Arquivos)
                {
                    StringBuilder s = new StringBuilder();
                    for (int i = 0; i < a.Pedacos.Count; i++) s.Append(i).Append('\n');
                    File.WriteAllText(Path.Combine(Novo, a.Nome + ".feito"), s.ToString());
                }
                File.WriteAllText(Path.Combine(Novo, "de.txt"), Util.ShaDe(Encoding.UTF8.GetBytes(t), Encoding.UTF8.GetByteCount(t)));
                File.Delete(p);
            }
            catch (Exception) { }
        }

        /// Poe (ou troca) so os rostos na versao que ja esta instalada
        public void PorRostos(string codigo)
        {
            Manifesto m = Instalado();
            if (m == null) throw new Falha("O jogo ainda não está instalado.");
            if (m.Rostos == null) throw new Falha("Esta versão não tem pacote de rostos.");
            Diz("Conferindo o código", 0, 0);
            byte[] chave = Cofre.Chave(codigo, m.Sal, m.Iteracoes);
            if (!Cofre.Serve(chave, m.Prova)) throw new Falha("Esse código não confere. Veja se copiou inteiro.");
            string pasta = Path.Combine(Raiz, "rostos.novo");
            string marca = Path.Combine(pasta, "de.txt");
            if (Directory.Exists(pasta) && (!File.Exists(marca) || File.ReadAllText(marca) != m.Rostos.Sha)) Util.ApagaPasta(pasta);
            Directory.CreateDirectory(pasta);
            File.WriteAllText(marca, m.Rostos.Sha);
            List<Arquivo> q = new List<Arquivo>();
            q.Add(m.Rostos);
            Juntar(m, q, pasta, new Dictionary<string, Origem>(), m.RostosTam);
            Diz("Abrindo os rostos", 0, 0);
            string aberto = Path.Combine(pasta, "rostos.pck");
            string sha = Cofre.Abrir(Path.Combine(pasta, m.Rostos.Nome), aberto, chave, delegate { return Parar; });
            string alvo = Path.Combine(Jogo, "rostos.pck"), nota = Path.Combine(Jogo, "rostos.txt");
            try
            {
                Util.Insiste(delegate
                {
                    if (File.Exists(nota)) File.Delete(nota);
                    if (File.Exists(alvo)) File.Delete(alvo);
                    File.Move(aberto, alvo);
                }, 12);
            }
            catch (Exception e) { throw new Falha("O jogo está aberto. Feche ele e tente de novo.", e); }
            File.WriteAllLines(nota, new string[] { m.Rostos.Sha, sha });
            Util.ApagaPasta(pasta);
        }

        // ---------------------------------------------------------------- pedacos

        class Destino { public Arquivo A; public int I; }

        /// Poe cada arquivo de pe na pasta: copia o que ja existe no computador, baixa o resto, confere tudo
        void Juntar(Manifesto m, List<Arquivo> quer, string pasta, Dictionary<string, Origem> fontes, long extra)
        {
            Espaco(quer, pasta, extra);
            for (int rodada = 0; rodada < 2; rodada++)
            {
                Preencher(m, quer, pasta, fontes);
                List<Arquivo> ruins = new List<Arquivo>();
                long total = 0, feito = 0;
                foreach (Arquivo a in quer) total += a.Tam;
                foreach (Arquivo a in quer)
                {
                    if (ShaArquivo(Path.Combine(pasta, a.Nome), feito, total) != a.Sha) ruins.Add(a);
                    feito += a.Tam;
                }
                if (ruins.Count == 0) return;
                foreach (Arquivo a in ruins) Reconferir(a, pasta);      // acha o pedaco ruim e deixa pra baixar de novo
            }
            throw new Falha("Os arquivos baixados não conferem. Tente de novo.");
        }

        void Espaco(List<Arquivo> quer, string pasta, long extra)
        {
            long precisa = extra + (200L << 20);
            foreach (Arquivo a in quer)
            {
                string p = Path.Combine(pasta, a.Nome);
                // SetLength reserva o arquivo inteiro logo de saida, entao o que ja existe nao conta de novo
                if (!File.Exists(p)) precisa += a.Tam;
            }
            long livre;
            try { livre = new DriveInfo(Path.GetPathRoot(Path.GetFullPath(pasta))).AvailableFreeSpace; }
            catch (Exception) { return; }
            if (livre < precisa)
                throw new Falha("Falta espaço no disco. Precisa de " + Util.Tamanho(precisa) + " livres e só tem " + Util.Tamanho(livre) + ".");
        }

        static HashSet<int> Feitos(string p, int n)
        {
            HashSet<int> r = new HashSet<int>();
            if (File.Exists(p)) foreach (string l in File.ReadAllLines(p)) { int i; if (int.TryParse(l, out i) && i >= 0 && i < n) r.Add(i); }
            return r;
        }

        void Preencher(Manifesto m, List<Arquivo> quer, string pasta, Dictionary<string, Origem> fontes)
        {
            Dictionary<Arquivo, FileStream> aberto = new Dictionary<Arquivo, FileStream>();
            Dictionary<Arquivo, StringBuilder> diario = new Dictionary<Arquivo, StringBuilder>();
            Dictionary<string, List<Destino>> falta = new Dictionary<string, List<Destino>>();
            List<Pedaco> fila = new List<Pedaco>();
            try
            {
                foreach (Arquivo a in quer)
                {
                    string p = Path.Combine(pasta, a.Nome), f = p + ".feito";
                    if (!File.Exists(p) || new FileInfo(p).Length != a.Tam) File.Delete(f);
                    HashSet<int> ok = Feitos(f, a.Pedacos.Count);
                    FileStream s = new FileStream(p, FileMode.OpenOrCreate, FileAccess.ReadWrite, FileShare.Read, 1 << 16);
                    aberto[a] = s;
                    if (s.Length != a.Tam) s.SetLength(a.Tam);
                    diario[a] = new StringBuilder();
                    for (int i = 0; i < a.Pedacos.Count; i++)
                    {
                        if (ok.Contains(i)) continue;
                        Pedaco q = a.Pedacos[i];
                        List<Destino> l;
                        if (!falta.TryGetValue(q.Sha, out l)) { l = new List<Destino>(); falta[q.Sha] = l; fila.Add(q); }
                        Destino d = new Destino(); d.A = a; d.I = i;
                        l.Add(d);
                    }
                }

                long pendente = 0;
                Action anota = delegate
                {
                    foreach (Arquivo a in quer)
                    {
                        if (diario[a].Length == 0) continue;
                        aberto[a].Flush(true);
                        File.AppendAllText(Path.Combine(pasta, a.Nome + ".feito"), diario[a].ToString());
                        diario[a].Length = 0;
                    }
                    pendente = 0;
                };
                Action<Pedaco, byte[]> grava = delegate(Pedaco q, byte[] b)
                {
                    foreach (Destino d in falta[q.Sha])
                    {
                        FileStream s = aberto[d.A];
                        s.Position = d.A.Pedacos[d.I].NoArquivo;
                        s.Write(b, 0, q.Tam);
                        diario[d.A].Append(d.I).Append('\n');
                    }
                    pendente += q.Tam;
                    if (pendente > 64 << 20) anota();
                };
                try
                {
                    Copiar(fila, fontes, grava);
                    Baixar(m, fila, grava);
                }
                finally { try { anota(); } catch (IOException) { } }
            }
            catch (IOException e)
            {
                if (Util.DiscoCheio(e)) throw new Falha("O disco encheu no meio. Libere espaço e tente de novo: continua de onde parou.", e);
                throw;
            }
            finally { foreach (FileStream s in aberto.Values) s.Close(); }
        }

        /// Tira da fila o que a versao instalada ja tem (conferindo, porque o disco tambem erra)
        void Copiar(List<Pedaco> fila, Dictionary<string, Origem> fontes, Action<Pedaco, byte[]> grava)
        {
            long total = 0, feito = 0;
            foreach (Pedaco q in fila) if (fontes.ContainsKey(q.Sha)) total += q.Tam;
            if (total == 0) return;
            List<Pedaco> sobra = new List<Pedaco>();
            Dictionary<string, FileStream> abertos = new Dictionary<string, FileStream>();
            byte[] b = new byte[0];
            try
            {
                foreach (Pedaco q in fila)
                {
                    Olha();
                    Origem o;
                    if (!fontes.TryGetValue(q.Sha, out o) || o.Tam != q.Tam) { sobra.Add(q); continue; }
                    FileStream s;
                    if (!abertos.TryGetValue(o.Arq, out s)) { s = new FileStream(o.Arq, FileMode.Open, FileAccess.Read, FileShare.ReadWrite, 1 << 16); abertos[o.Arq] = s; }
                    if (b.Length < q.Tam) b = new byte[q.Tam];
                    s.Position = o.Pos;
                    Cofre.Cheio(s, b, q.Tam);
                    if (Util.ShaDe(b, q.Tam) == q.Sha) grava(q, b); else sobra.Add(q);
                    feito += q.Tam;
                    Diz("Aproveitando o que já está aqui", feito, total);
                }
            }
            finally { foreach (FileStream s in abertos.Values) s.Close(); }
            fila.Clear();
            fila.AddRange(sobra);
        }

        const int LANCE = 32 << 20;         // quanto pede de uma vez

        void Baixar(Manifesto m, List<Pedaco> fila, Action<Pedaco, byte[]> grava)
        {
            if (fila.Count == 0) return;
            fila.Sort(delegate(Pedaco a, Pedaco b) { return a.Bloco != b.Bloco ? a.Bloco.CompareTo(b.Bloco) : a.Pos.CompareTo(b.Pos); });
            long total = 0;
            foreach (Pedaco q in fila) total += q.TamNoBloco;
            Marcador marca = new Marcador(this, total);
            int i = 0, erros = 0;
            while (i < fila.Count)
            {
                Olha();
                // junta pedacos vizinhos num pedido so
                int j = i + 1;
                long fim = fila[i].Pos + fila[i].TamNoBloco;
                while (j < fila.Count && fila[j].Bloco == fila[i].Bloco && fila[j].Pos == fim && fim - fila[i].Pos < LANCE) { fim += fila[j].TamNoBloco; j++; }
                int antes = i; long veio = marca.Tudo;
                try { Lance(m, fila, ref i, j, fim, marca, grava); erros = 0; }
                catch (Exception e)
                {
                    Olha();
                    if (!(e is WebException || e is IOException || e is InvalidDataException || e is ObjectDisposedException) || Util.DiscoCheio(e)) throw;
                    if (e is InvalidDataException) _meio = 0;           // chegou errado: esse pedaco volta do comeco
                    else if (i > antes || marca.Tudo > veio) erros = 0;
                    erros++;
                    WebException w = e as WebException;
                    HttpWebResponse r = w == null ? null : w.Response as HttpWebResponse;
                    if (r != null && (int)r.StatusCode == 404) throw new Falha("Falta um arquivo desta versão no GitHub. Avise o Gustavo.", e);
                    if (erros >= 7) throw new Falha("A internet caiu no meio do download. Tente de novo: continua de onde parou.", e);
                    marca.Volta(_meio);
                    Diz("A conexão caiu, tentando de novo", marca.Feito, total);
                    for (int k = 0; k < Math.Min(1 << erros, 20) * 5; k++) { Olha(); Thread.Sleep(EsperaCurta ? 10 : 200); }
                }
            }
            Baixado += total;
        }
        // pedaco que a conexao largou pela metade: o proximo pedido continua dele
        byte[] _junto = new byte[0]; int _meio; string _meioSha;
        public bool EsperaCurta;            // so pros testes nao demorarem

        void Lance(Manifesto m, List<Pedaco> fila, ref int i, int j, long fim, Marcador marca, Action<Pedaco, byte[]> grava)
        {
            Bloco bl = m.Blocos[fila[i].Bloco];
            if (_meioSha != fila[i].Sha || _meio >= fila[i].TamNoBloco) { _meio = 0; _meioSha = fila[i].Sha; }
            long de = fila[i].Pos + _meio;
            using (HttpWebResponse r = _rede.Abrir(_rede.Endereco(bl.Tag, bl.Nome), de, fim - 1, 30000, false))
            using (Stream s = r.GetResponseStream())
            {
                byte[] b = new byte[1 << 16];
                if (r.StatusCode == HttpStatusCode.OK)
                {
                    // servidor que nao sabe mandar pedaco: anda ate o lugar
                    long pula = de;
                    while (pula > 0) { Olha(); int n = s.Read(b, 0, (int)Math.Min(b.Length, pula)); if (n <= 0) throw new EndOfStreamException(); pula -= n; }
                }
                else if (r.StatusCode != HttpStatusCode.PartialContent) throw new WebException("resposta " + (int)r.StatusCode);
                byte[] solto = new byte[0];
                while (i < j)
                {
                    Pedaco q = fila[i];
                    if (_junto.Length < q.TamNoBloco) Array.Resize(ref _junto, q.TamNoBloco);
                    _meioSha = q.Sha;
                    while (_meio < q.TamNoBloco)
                    {
                        Olha();
                        int n = s.Read(_junto, _meio, Math.Min(1 << 16, q.TamNoBloco - _meio));
                        if (n <= 0) throw new EndOfStreamException();
                        _meio += n;
                        marca.Anda(n);
                    }
                    byte[] cru = _junto;
                    if (q.TamNoBloco < q.Tam)
                    {
                        if (solto.Length < q.Tam) solto = new byte[q.Tam];
                        using (DeflateStream z = new DeflateStream(new MemoryStream(_junto, 0, q.TamNoBloco), CompressionMode.Decompress)) Cofre.Cheio(z, solto, q.Tam);
                        cru = solto;
                    }
                    if (Util.ShaDe(cru, q.Tam) != q.Sha) throw new InvalidDataException("pedaço não confere");
                    grava(q, cru);
                    marca.Fecha(q.TamNoBloco);
                    _meio = 0;
                    i++;
                }
            }
        }

        /// Conta velocidade pelos ultimos segundos, que e o que a pessoa sente
        class Marcador
        {
            readonly Obra _o; readonly long _total;
            readonly Queue<KeyValuePair<double, long>> _hist = new Queue<KeyValuePair<double, long>>();
            readonly Stopwatch _r = Stopwatch.StartNew();
            long _certo, _solto, _tudo; double _ultimo = -1;
            public long Feito { get { return _certo + _solto; } }
            public Marcador(Obra o, long total) { _o = o; _total = total; }
            public void Fecha(long n) { _certo += n; _solto -= n; }
            public long Tudo { get { return _tudo; } }
            public void Volta(int meio) { _solto = meio; _hist.Clear(); }
            public void Anda(long n)
            {
                _solto += n; _tudo += n;
                double t = _r.Elapsed.TotalSeconds;
                if (t - _ultimo < 0.2 && Feito < _total) return;
                _ultimo = t;
                _hist.Enqueue(new KeyValuePair<double, long>(t, _tudo));
                while (_hist.Count > 2 && t - _hist.Peek().Key > 8) _hist.Dequeue();
                Andamento a = new Andamento();
                a.Fase = "Baixando"; a.Baixando = true; a.Feito = Feito; a.Total = _total;
                double dt = t - _hist.Peek().Key;
                if (dt > 1) { a.PorSegundo = (_tudo - _hist.Peek().Value) / dt; if (a.PorSegundo > 0) a.Falta = (_total - Feito) / a.PorSegundo; }
                if (_o.Conta != null) _o.Conta(a);
            }
        }

        string ShaArquivo(string p, long antes, long total)
        {
            using (HashAlgorithm h = Util.Sha())
            using (FileStream s = new FileStream(p, FileMode.Open, FileAccess.Read, FileShare.Read, 1 << 20))
            {
                byte[] b = new byte[4 << 20];
                int n; long feito = antes;
                while ((n = s.Read(b, 0, b.Length)) > 0)
                {
                    Olha();
                    h.TransformBlock(b, 0, n, null, 0);
                    feito += n;
                    Diz("Conferindo", feito, total);
                }
                h.TransformFinalBlock(b, 0, 0);
                return Util.Hex(h.Hash);
            }
        }

        void Reconferir(Arquivo a, string pasta)
        {
            StringBuilder ok = new StringBuilder();
            string p = Path.Combine(pasta, a.Nome);
            using (FileStream s = File.OpenRead(p))
                for (int i = 0; i < a.Pedacos.Count; i++)
                {
                    Olha();
                    Pedaco q = a.Pedacos[i];
                    byte[] b = new byte[q.Tam];
                    s.Position = q.NoArquivo;
                    Cofre.Cheio(s, b, q.Tam);
                    if (Util.ShaDe(b, q.Tam) == q.Sha) ok.Append(i).Append('\n');
                }
            File.WriteAllText(p + ".feito", ok.ToString());
        }

        void Diz(string fase, long feito, long total)
        {
            if (Conta == null) return;
            Andamento a = new Andamento();
            a.Fase = fase; a.Feito = feito; a.Total = total;
            Conta(a);
        }

        /// Baixa o proprio instalador novo e devolve onde ele ficou, ja conferido
        public string BaixarInstalador(Manifesto m, string pasta)
        {
            Directory.CreateDirectory(pasta);
            string p = Path.Combine(pasta, "instalador.novo");
            for (int i = 1; ; i++)
            {
                try
                {
                    using (HttpWebResponse r = _rede.Abrir(_rede.Endereco(m.Tag, m.InstaladorNome), -1, -1, 30000, false))
                    using (Stream s = r.GetResponseStream())
                    using (FileStream f = new FileStream(p, FileMode.Create, FileAccess.Write, FileShare.None))
                    {
                        byte[] b = new byte[1 << 16]; int n;
                        while ((n = s.Read(b, 0, b.Length)) > 0)
                        {
                            Olha(); f.Write(b, 0, n);
                            if (f.Length > m.InstaladorTam) break;
                        }
                    }
                    using (HashAlgorithm h = Util.Sha()) using (FileStream f = File.OpenRead(p))
                        if (Util.Hex(h.ComputeHash(f)) == m.InstaladorSha) return p;
                }
                catch (WebException) { Olha(); }
                catch (IOException) { Olha(); }
                if (i >= 3) { try { File.Delete(p); } catch (IOException) { } throw new Falha("Não consegui baixar o instalador novo."); }
                Thread.Sleep(EsperaCurta ? 10 : 1000 * i);
            }
        }
    }
}
