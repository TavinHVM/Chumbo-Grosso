// Chama o nucleo do instalador pela linha de comando, pros testes de ferramentas/teste/prova_instalador.py. Nao vai pros amigos.
using System;
using System.IO;
using ChumboGrosso;

static class Prova
{
    static int Main(string[] a)
    {
        Rede r = new Rede(a[1]);
        try
        {
            if (a[0] == "procurar") { Novidade n = r.Procurar(3000); Console.WriteLine("OK " + n.Tag + " " + n.Notas.Replace("\n", " ")); return 0; }
            Obra o = new Obra(a[2], r);
            o.EsperaCurta = true;
            long corta = a.Length > 4 ? long.Parse(a[4]) : 0;
            string fases = "";
            o.Conta = delegate(Andamento x)
            {
                if (!fases.EndsWith(x.Fase + ";")) fases += x.Fase + ";";
                if (corta > 0 && x.Baixando && x.Feito >= corta) o.Cancelar();
            };
            if (a[0] == "recuperar") { o.Recuperar(); Console.WriteLine("OK " + (o.Instalado() == null ? "nada" : o.Instalado().Versao)); return 0; }
            string codigo = a[3] == "-" ? null : a[3];
            if (a[0] == "rostos") o.PorRostos(codigo);
            else
            {
                Manifesto m = r.BaixarManifesto(r.Procurar(3000).Tag);
                Console.WriteLine("vai baixar " + o.QuantoBaixa(m, codigo != null));
                o.Montar(m, codigo);
            }
            Console.WriteLine("OK " + o.Instalado().Versao + " baixou " + o.Baixado + " rostos " + o.TemRostos() + " aviso [" + o.AvisoRostos + "] " + fases);
            return 0;
        }
        catch (Cancelado) { Console.WriteLine("CANCELADO"); return 4; }
        catch (Falha f) { Console.WriteLine("FALHA " + f.Message); if (Environment.GetEnvironmentVariable("DETALHE") != null) Console.WriteLine(f.InnerException); return 1; }
    }
}
