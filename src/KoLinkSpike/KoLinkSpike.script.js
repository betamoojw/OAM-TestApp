// Spike: internal KO connections (OGM-Common). ES3 only (ETS JScript).
// The tables below simulate what the producer would generate from the app (module KO layout + KO texts).
// Layout "A" = TestApp as released, layout "B" = LOG moved by +10 KOs (simulated module update).

// The producer does not replace config placeholders inside scripts, so the layout id comes in via the
// calculation/button parameters ("layout":"%KLS_Layout%" in the XML attributes) and is set on every call.
var KLS_Layout = "?";

function KLS_useLayout(context) {
    if (context && context.layout) KLS_Layout = String(context.layout);
}

var KLS_Layouts = {
    "A": { "BTN": 100, "LOG": 340 },
    "B": { "BTN": 100, "LOG": 350 },
    "C": { "BTN": 100, "LOG": 360 }
};

// share KOs: number -> text (fixed numbers, KoSingleOffset already applied)
var KLS_ShareKos = [
    { p: "BASE", n: 1, t: "OpenBUS: In Betrieb", s: "1 Byte" },
    { p: "BASE", n: 2, t: "OpenBUS: Uhrzeit", s: "3 Bytes" },
    { p: "BASE", n: 3, t: "OpenBUS: Datum", s: "3 Bytes" },
    { p: "BASE", n: 4, t: "OpenBUS: Uhrzeit/Datum", s: "8 Bytes" },
    { p: "BASE", n: 5, t: "OpenBUS: Sommerzeit aktiv", s: "1 Bit" },
    { p: "BASE", n: 6, t: "OpenBUS: Speichern", s: "1 Bit" },
    { p: "BASE", n: 7, t: "OpenBUS: Diagnose", s: "14 Bytes" },
    { p: "LOG", n: 15, t: "Logik: Urlaub", s: "1 Bit" },
    { p: "LOG", n: 16, t: "Logik: Welcher Feiertag ist heute?", s: "1 Byte" },
    { p: "LOG", n: 17, t: "Logik: Welcher Feiertag ist morgen?", s: "1 Byte" }
];

// template modules: block size, channel count, KO texts per index (1-based in ref)
var KLS_TemplModules = [
    {
        p: "BTN", name: "Taster", channels: 20, size: 12, nameParam: "",
        kos: [["Sperre", "1 Bit"], ["Eingang 1", "1 Bit"], ["Eingang 2", "1 Bit"],
              ["Status 1", "1 Byte"], ["Status 2", "1 Byte"], ["Status 3", "1 Byte"],
              ["Ausgang 1", "2 Bytes"], ["Ausgang 2", "2 Bytes"], ["Ausgang 3", "2 Bytes"],
              ["Ausgang 4", "1 Bit"], ["Ausgang 5", "1 Bit"], ["Ausgang 6", "1 Bit"]]
    },
    {
        p: "LOG", name: "Logik", channels: 20, size: 3, nameParam: "LOG_f~Name",
        kos: [["Eingang 1", "1 Bit"], ["Eingang 2", "1 Bit"], ["Ausgang", "1 Bit"]]
    }
];

function KLS_offset(prefix) {
    var l = KLS_Layouts[KLS_Layout];
    return l ? l[prefix] : undefined;
}

// KO number -> { ref, text, mod, ch } or null
function KLS_lookup(num) {
    var i;
    for (i = 0; i < KLS_ShareKos.length; i++) {
        if (KLS_ShareKos[i].n == num)
            return { ref: KLS_ShareKos[i].p + "/0/" + num, text: KLS_ShareKos[i].t + " · " + KLS_ShareKos[i].s, mod: null, ch: 0 };
    }
    for (i = 0; i < KLS_TemplModules.length; i++) {
        var m = KLS_TemplModules[i];
        var off = KLS_offset(m.p);
        if (off === undefined) continue;
        if (num >= off && num < off + m.size * m.channels) {
            var ch = Math.floor((num - off) / m.size) + 1;
            var idx = (num - off) % m.size;
            var ko = m.kos[idx];
            return { ref: m.p + "/" + ch + "/" + (idx + 1), text: m.name + " " + ch + ": " + ko[0] + " · " + ko[1], mod: m, ch: ch };
        }
    }
    return null;
}

// "LOG/5/1" -> KO number in the current layout, -1 if not resolvable
function KLS_refToNum(ref) {
    var parts = String(ref).split("/");
    if (parts.length != 3) return -1;
    var prefix = parts[0];
    var ch = parseInt(parts[1], 10);
    var idx = parseInt(parts[2], 10);
    var i;
    if (ch == 0) {
        for (i = 0; i < KLS_ShareKos.length; i++) {
            if (KLS_ShareKos[i].p == prefix && KLS_ShareKos[i].n == idx) return idx;
        }
        return -1;
    }
    for (i = 0; i < KLS_TemplModules.length; i++) {
        var m = KLS_TemplModules[i];
        if (m.p != prefix) continue;
        var off = KLS_offset(prefix);
        if (off === undefined || ch < 1 || ch > m.channels || idx < 1 || idx > m.size) return -1;
        return off + (ch - 1) * m.size + (idx - 1);
    }
    return -1;
}

function KLS_two(n) {
    return (n < 10 ? "0" : "") + n;
}

function KLS_trace(old, entry) {
    var d = new Date();
    var s = (old ? old + " | " : "") + KLS_two(d.getHours()) + ":" + KLS_two(d.getMinutes()) + ":" + KLS_two(d.getSeconds()) + " " + entry + " @" + KLS_Layout;
    if (s.length > 250) s = "…" + s.substr(s.length - 249);
    return s;
}

// Each side stores (ETS-only): koRef = symbolic reference and layout = "<layout>@<KO number>", i.e. the layout
// the reference was resolved in and the KO number it resolved to. Round 2 showed that the ETS restores some
// ETS-only parameters to their old value after an update, but not the layout parameter, so both live in it.
// The number tells "untouched since the update" from "changed by the user".

// "B@362" -> { id: "B", at: "362" }; old values without "@" -> at ""
function KLS_parseLayout(v) {
    v = String(v || "");
    var i = v.indexOf("@");
    return i < 0 ? { id: v, at: "" } : { id: v.substr(0, i), at: v.substr(i + 1) };
}

function KLS_layoutValue(num) {
    return KLS_Layout + "@" + num;
}

// true if the reference was resolved in another layout and the number was not changed since
function KLS_isStale(koRef, layout, num) {
    var l = KLS_parseLayout(layout);
    return koRef != "" && l.id != "" && l.id != KLS_Layout && l.at == String(num);
}

// LR: KO number changed -> reference + text
function KLS_calcNumToRef(input, output, context) {
    KLS_useLayout(context);
    output.traceR = KLS_trace(output.traceR, "LR n=" + input.num + " ref=" + output.koRef + " lay=" + output.layout);
    if (KLS_isStale(output.koRef, output.layout, input.num)) {
        // still the number from the old layout: resolve the stored reference instead of the number
        var expected = KLS_refToNum(output.koRef);
        if (expected < 0) {
            output.text = "⚠ " + output.koRef + " gibt es in dieser Version nicht mehr (KO " + input.num + ")";
            return;
        }
        if (expected != input.num) {
            // RL sets the new number, the LR run that follows ends below
            output.text = "⚠ KO-Belegung geändert: " + input.num + " → " + expected + " (" + output.koRef + ")";
            return;
        }
        // same number in the new layout: take it over silently
    }
    if (input.num == 0) {
        output.koRef = "";
        output.text = "";
        output.layout = KLS_layoutValue(0);
        return;
    }
    var info = KLS_lookup(input.num);
    output.koRef = info ? info.ref : "";
    output.text = info ? info.text : "KO " + input.num + " ist in dieser Applikation nicht belegt";
    output.layout = KLS_layoutValue(input.num);
}

// RL: called by the ETS on an application update (old reference, new layout) and whenever a
// reference parameter changes. Repairs the KO number when the layout changed and the user did not touch it.
function KLS_calcRefToNum(input, output, context) {
    KLS_useLayout(context);
    var entry = "RL ref=" + input.koRef + " lay=" + input.layout + " n=" + output.num;
    if (KLS_isStale(input.koRef, input.layout, output.num)) {
        var expected = KLS_refToNum(input.koRef);
        if (expected >= 0 && expected != output.num) {
            entry += " -> " + expected;
            output.num = expected;
        }
    }
    output.traceL = KLS_trace(output.traceL, entry);
}

function KLS_channelName(info, device) {
    if (!info || !info.mod || !info.mod.nameParam) return "";
    var p = device.getParameterByName(info.mod.nameParam.replace("~", info.ch));
    return p && p.value ? " „" + p.value + "“" : "";
}

// Button: check every connection against its stored reference, optionally repair the KO number
function KLS_btnRepair(device, online, progress, context) {
    KLS_useLayout(context);
    var sides = ["Src", "Dst"];
    var lines = [];
    var changed = 0, broken = 0;
    for (var s = 1; s <= 4; s++) {
        for (var k = 0; k < sides.length; k++) {
            var base = "KLS_S" + s + sides[k];
            var pNum = device.getParameterByName(base);
            var pRef = device.getParameterByName(base + "Ref");
            var pLayout = device.getParameterByName(base + "Layout");
            var pText = device.getParameterByName(base + "Text");
            var num = parseInt(pNum.value, 10);
            var ref = pRef.value;
            var label = "Nr " + s + " " + (k == 0 ? "Quelle" : "Ziel ");
            if (num == 0 && ref == "") continue;
            if (ref == "") {
                lines.push(label + " KO " + num + ": keine Referenz gespeichert");
                continue;
            }
            var expected = KLS_refToNum(ref);
            if (expected < 0) {
                broken++;
                lines.push(label + " " + ref + ": nicht auflösbar (Modul/Kanal fehlt) – unverändert");
                continue;
            }
            var info = KLS_lookup(expected);
            if (expected != num) {
                changed++;
                lines.push(label + " " + ref + ": KO " + num + " -> " + expected + (context.repair ? "" : " (nur geprüft)"));
            } else if (pLayout.value != KLS_layoutValue(num)) {
                lines.push(label + " " + ref + ": KO " + num + " unverändert, Layout " + pLayout.value + " -> " + KLS_layoutValue(num));
            }
            if (context.repair) {
                pLayout.value = KLS_layoutValue(expected);
                if (expected != num) pNum.value = expected; // triggers LR, which now matches the layout
                pText.value = info.text + KLS_channelName(info, device);
            }
        }
    }
    var head = (context.repair ? "Reparatur" : "Prüfung") + " mit Layout " + KLS_Layout + ": " + changed + " geändert, " + broken + " nicht auflösbar";
    device.getParameterByName("KLS_Result").value = head + (lines.length ? "\n" + lines.join("\n") : "");
}
