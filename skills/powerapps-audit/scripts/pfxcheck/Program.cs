// Power Fx compiler check for pa.yaml formulas (Microsoft.PowerFx.Core, github.com/microsoft/Power-Fx).
// usage: pfxcheck <in.json> <out.json> parse|check [v1]
//   parse: exact syntax errors (the reliable signal)
//   check: bind errors too. Unknown names (controls, variables, data sources, canvas enums) are declared as
//          Deferred and the formula re-checked, so what remains is syntax, unknown functions, arity and types.
//          Canvas-only functions (Navigate, Notify, Select, User, Choices...) are unsupported here: expect noise.
using System.Reflection;
using System.Text.Json;
using System.Text.RegularExpressions;
using Microsoft.PowerFx;
using Microsoft.PowerFx.Types;

var items = JsonSerializer.Deserialize<List<Dictionary<string, string>>>(File.ReadAllText(args[0]));
var mode = args.Length > 2 ? args[2] : "parse";
var cfg = args.Length > 3 && args[3] == "v1" ? new PowerFxConfig(Features.PowerFxV1) : new PowerFxConfig();
cfg.SymbolTable.EnableMutationFunctions();
try { cfg.EnableRegExFunctions(TimeSpan.FromSeconds(5), 100); } catch { }
try { cfg.EnableSetFunction(); } catch { }
var engine = new RecalcEngine(cfg);
var popts = new ParserOptions { AllowsSideEffects = true };
var deferredProp = typeof(FormulaType).GetProperty("Deferred");
FormulaType loose = deferredProp != null ? (FormulaType)deferredProp.GetValue(null) : FormulaType.UntypedObject;
var ver = typeof(Engine).Assembly.GetCustomAttribute<AssemblyInformationalVersionAttribute>()?.InformationalVersion ?? "?";
var symbols = new SymbolTable();
var known = new HashSet<string>();
var nameErr = new Regex("Name isn't valid. '(.+?)' isn't recognized");
var results = new List<object>();
foreach (var it in items)
{
    var f = it["f"];
    if (mode == "parse")
    {
        var p = engine.Parse(f, popts);
        if (!p.IsSuccess) results.Add(new { id = it["id"], errors = p.Errors.Select(e => new { msg = e.Message, s = e.Span?.Min ?? -1, e2 = e.Span?.Lim ?? -1 }) });
        continue;
    }
    CheckResult cr = null;
    for (int pass = 0; pass < 60; pass++)
    {
        cr = engine.Check(f, popts, symbols);
        var added = false;
        foreach (var e in cr.Errors)
        {
            var m = nameErr.Match(e.Message);
            if (m.Success && known.Add(m.Groups[1].Value)) { try { symbols.AddVariable(m.Groups[1].Value, loose, mutable: true); added = true; } catch { } }
        }
        if (!added) break;
    }
    var errs = cr.Errors.Where(e => !e.IsWarning).Select(e => new { msg = e.Message, s = e.Span?.Min ?? -1, e2 = e.Span?.Lim ?? -1 }).ToList();
    if (errs.Count > 0) results.Add(new { id = it["id"], errors = errs });
}
File.WriteAllText(args[1], JsonSerializer.Serialize(results));
Console.Error.WriteLine($"Power Fx compiler {mode}: {items.Count} formulas, {results.Count} with errors");
