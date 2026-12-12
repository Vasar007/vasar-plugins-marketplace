using System;
using System.Diagnostics;
using System.IO;
using System.Text;

// A PowerShell function drops -- and splits comma arguments before its body runs.
internal static class CodexEval
{
    private static void AppendArgument(StringBuilder line, string value)
    {
        if (line.Length > 0) line.Append(' ');
        line.Append('"');
        int slashes = 0;
        foreach (char c in value)
        {
            if (c == '\\')
            {
                slashes++;
                continue;
            }

            // In Windows argv, backslashes before a quote need a second escape.
            line.Append('\\', c == '"' ? 2 * slashes + 1 : slashes);
            line.Append(c);
            slashes = 0;
        }
        line.Append('\\', 2 * slashes);
        line.Append('"');
    }

    private static int Main(string[] args)
    {
        bool eval = args.Length >= 2 && args[0] == "plugin" && args[1] == "eval";
        string variable = eval ? "VASAR_CODEX_PYTHON" : "VASAR_CODEX_NATIVE";
        string exe = Environment.GetEnvironmentVariable(variable);
        if (String.IsNullOrEmpty(exe) || !Path.IsPathRooted(exe) || !File.Exists(exe))
        {
            Console.Error.WriteLine("Missing program for " + variable + ". Reload the PowerShell profile.");
            return 2;
        }

        var line = new StringBuilder();
        if (eval)
        {
            AppendArgument(line, "-I");
            AppendArgument(line, "-B");
            AppendArgument(line, Path.Combine(AppDomain.CurrentDomain.BaseDirectory, "codex_eval.py"));
        }
        for (int i = eval ? 2 : 0; i < args.Length; i++)
        {
            AppendArgument(line, args[i]);
        }

        var start = new ProcessStartInfo(exe, line.ToString()) { UseShellExecute = false };
        Console.CancelKeyPress += (sender, e) => { e.Cancel = true; };
        using (var child = Process.Start(start))
        {
            child.WaitForExit();
            return child.ExitCode;
        }
    }
}
