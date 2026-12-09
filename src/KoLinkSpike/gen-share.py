#!/usr/bin/env python3
"""Generates KoLinkSpike.share.xml (spike for internal KO connections in OGM-Common).

Run: python3 src/KoLinkSpike/gen-share.py  (writes src/KoLinkSpike/KoLinkSpike.share.xml)
Spike only — the real feature will live in OGM-Common/src/Common.share.xml with producer-generated tables.
"""
import os

SLOTS = 4
SIDES = [("Src", "Quelle"), ("Dst", "Ziel")]


def pid(n):  # ETS-only parameter (no memory)
    return f"%AID%_P-%TT%{n:05d}"


def upid(n):  # memory parameter (inside union)
    return f"%AID%_UP-%TT%{n:05d}"


def ref(p):
    # "%AID%_P-%TT%00100" -> "%AID%_P-%TT%00100_R-%TT%0010001"
    return f"{p}_R-%TT%{p[-5:]}01"


params = []      # xml lines for <Parameters> outside union
union = []       # xml lines inside union
refs = []        # all parameter ids
calcs = []
slots = []       # per slot dict of ids

offset = 0
for s in range(1, SLOTS + 1):
    base = s * 100
    d = {"nr": s}
    for i, (side, label) in enumerate(SIDES):
        b = base + i * 10
        num = upid(b)
        union.append(
            f'<Parameter Id="{num}" Name="S{s}{side}" Offset="{offset}" BitOffset="0" '
            f'ParameterType="%AID%_PT-KLSKoNumber" Text="{label} KO" Value="0" />')
        offset += 2
        d[side] = {
            "num": num,
            "text": pid(b + 1),
            "ref": pid(b + 2),
            "layout": pid(b + 3),
            "traceL": pid(b + 4),
            "traceR": pid(b + 5),
        }
        params += [
            f'<Parameter Id="{pid(b + 1)}" Name="S{s}{side}Text" ParameterType="%AID%_PT-KLSText80" Text="{label}" Value="" Access="Read" />',
            f'<Parameter Id="{pid(b + 2)}" Name="S{s}{side}Ref" ParameterType="%AID%_PT-KLSText80" Text="{label} Referenz" Value="" Access="Read" />',
            f'<Parameter Id="{pid(b + 3)}" Name="S{s}{side}Layout" ParameterType="%AID%_PT-KLSText80" Text="{label} Layout@KO" Value="" Access="Read" />',
            f'<Parameter Id="{pid(b + 4)}" Name="S{s}{side}TraceL" ParameterType="%AID%_PT-KLSTrace" Text="{label} Trace RL" Value="" Access="Read" />',
            f'<Parameter Id="{pid(b + 5)}" Name="S{s}{side}TraceR" ParameterType="%AID%_PT-KLSTrace" Text="{label} Trace LR" Value="" Access="Read" />',
        ]
        refs += [num] + [d[side][k] for k in ("text", "ref", "layout", "traceL", "traceR")]
        calcs.append(f'''<ParameterCalculation Id="%AID%_PC-%TT%{b:05d}" Language="JavaScript" Name="KoLink{s}{side}" LRTransformationFunc="KLS_calcNumToRef" LRTransformationParameters="{{&quot;slot&quot;:{s},&quot;side&quot;:&quot;{side}&quot;,&quot;layout&quot;:&quot;%KLS_Layout%&quot;}}" RLTransformationFunc="KLS_calcRefToNum" RLTransformationParameters="{{&quot;slot&quot;:{s},&quot;side&quot;:&quot;{side}&quot;,&quot;layout&quot;:&quot;%KLS_Layout%&quot;}}">
                <LParameters>
                  <ParameterRefRef RefId="{ref(num)}" AliasName="num" />
                  <ParameterRefRef RefId="{ref(d[side]['traceL'])}" AliasName="traceL" />
                </LParameters>
                <RParameters>
                  <ParameterRefRef RefId="{ref(d[side]['ref'])}" AliasName="koRef" />
                  <ParameterRefRef RefId="{ref(d[side]['text'])}" AliasName="text" />
                  <ParameterRefRef RefId="{ref(d[side]['layout'])}" AliasName="layout" />
                  <ParameterRefRef RefId="{ref(d[side]['traceR'])}" AliasName="traceR" />
                </RParameters>
              </ParameterCalculation>''')
    mode = upid(base + 50)
    union.append(
        f'<Parameter Id="{mode}" Name="S{s}Mode" Offset="{offset}" BitOffset="0" '
        f'ParameterType="%AID%_PT-KLSMode" Text="Modus" Value="0" />')
    offset += 1
    d["mode"] = mode
    refs.append(mode)
    slots.append(d)

params += [
    f'<Parameter Id="{pid(900)}" Name="Result" ParameterType="%AID%_PT-KLSResult" Text="Ergebnis" Value="" Access="Read" />',
    f'<Parameter Id="{pid(901)}" Name="ShowDiag" ParameterType="%AID%_PT-KLSYesNo" Text="Diagnose anzeigen" Value="1" />',
]
refs += [pid(900), pid(901)]


def rr(p, extra=""):
    return f'<ParameterRefRef RefId="{ref(p)}"{extra} />'


rows = []
for d in slots:
    s = d["nr"]
    rows.append(f'''<ParameterBlock Id="%AID%_PB-nnn" Name="Slot{s}" Inline="true" Layout="Grid">
                  <Rows><Row Id="%AID%_PB-nnn_R-1" Name="Row1" /></Rows>
                  <Columns>
                    <Column Id="%AID%_PB-nnn_C-1" Name="Col1" Width="4%" />
                    <Column Id="%AID%_PB-nnn_C-2" Name="Col2" Width="11%" />
                    <Column Id="%AID%_PB-nnn_C-3" Name="Col3" Width="27%" />
                    <Column Id="%AID%_PB-nnn_C-4" Name="Col4" Width="11%" />
                    <Column Id="%AID%_PB-nnn_C-5" Name="Col5" Width="27%" />
                    <Column Id="%AID%_PB-nnn_C-6" Name="Col6" Width="20%" />
                  </Columns>
                  <ParameterSeparator Id="%AID%_PS-nnn" Text="{s}" Cell="1,1" />
                  {rr(d["Src"]["num"], ' Cell="1,2"')}
                  {rr(d["Src"]["text"], ' Cell="1,3"')}
                  {rr(d["Dst"]["num"], ' Cell="1,4"')}
                  {rr(d["Dst"]["text"], ' Cell="1,5"')}
                  {rr(d["mode"], ' Cell="1,6"')}
                </ParameterBlock>''')

diag = []
for d in slots:
    s = d["nr"]
    diag.append(f'<ParameterSeparator Id="%AID%_PS-nnn" Text="Verbindung {s}" UIHint="Headline" />')
    for side, _ in SIDES:
        for k in ("ref", "layout", "traceR", "traceL"):
            diag.append(rr(d[side][k], ' IndentLevel="1"'))

NL = "\n              "
xml = f'''<?xml version="1.0" encoding="utf-8"?>
<!-- GENERATED by gen-share.py — do not edit by hand. Spike for internal KO connections (OGM-Common). -->
<KNX xmlns:op="http://github.com/RealOpenBUS/OpenBUS-Producer" xmlns="http://knx.org/xml/project/20" CreatedBy="KNX MT" ToolVersion="5.1.255.16695">
  <op:nowarn id="3" regex="KLS_" />
  <ManufacturerData>
    <Manufacturer RefId="M-00FA">
      <ApplicationPrograms>
        <ApplicationProgram Id="%AID%" ApplicationNumber="201" ApplicationVersion="1" ProgramType="ApplicationProgram" MaskVersion="MV-07B0" Name="KLS" LoadProcedureStyle="MergedProcedure" PeiType="0" DefaultLanguage="de" DynamicTableManagement="false" Linkable="false" MinEtsVersion="4.0">
          <Static>
            <ParameterTypes>
              <ParameterType Id="%AID%_PT-KLSKoNumber" Name="KLSKoNumber">
                <TypeNumber SizeInBit="16" Type="unsignedInt" minInclusive="0" maxInclusive="%MaxKoNumber%" />
              </ParameterType>
              <ParameterType Id="%AID%_PT-KLSMode" Name="KLSMode">
                <TypeRestriction Base="Value" SizeInBit="8" UIHint="DropDown">
                  <Enumeration Text="Intern" Value="0" Id="%ENID%" />
                  <Enumeration Text="Intern + senden" Value="1" Id="%ENID%" />
                </TypeRestriction>
              </ParameterType>
              <ParameterType Id="%AID%_PT-KLSYesNo" Name="KLSYesNo">
                <TypeRestriction Base="Value" SizeInBit="1">
                  <Enumeration Text="Nein" Value="0" Id="%ENID%" />
                  <Enumeration Text="Ja" Value="1" Id="%ENID%" />
                </TypeRestriction>
              </ParameterType>
              <ParameterType Id="%AID%_PT-KLSText80" Name="KLSText80">
                <TypeText SizeInBit="640" />
              </ParameterType>
              <ParameterType Id="%AID%_PT-KLSTrace" Name="KLSTrace">
                <TypeText SizeInBit="2048" />
              </ParameterType>
              <ParameterType Id="%AID%_PT-KLSResult" Name="KLSResult">
                <TypeText SizeInBit="16384" />
              </ParameterType>
            </ParameterTypes>
            <Parameters>
              <Union SizeInBit="{offset * 8}">
                <Memory CodeSegment="%AID%_RS-04-00000" Offset="0" BitOffset="0" />
                {(NL + "  ").join(union)}
              </Union>
              {NL.join(params)}
            </Parameters>
            <ParameterRefs>
              {NL.join(f'<ParameterRef Id="{ref(p)}" RefId="{p}" />' for p in refs)}
            </ParameterRefs>
            <ParameterCalculations>
              {NL.join(calcs)}
            </ParameterCalculations>
            <ComObjectTable>
            </ComObjectTable>
            <ComObjectRefs>
            </ComObjectRefs>
            <Script>
              <op:include href="KoLinkSpike.script.js" prefix="KLS" type="script" />
            </Script>
          </Static>
          <Dynamic>
            <Channel Id="%AID%_CH-%PREFIX%" Number="%PREFIX%" Name="Main" Text="KO-Verbindungen (Spike)" Icon="swap-horizontal" HelpContext="Empty">
              <ParameterBlock Id="%AID%_PB-nnn" Name="Links" Text="Interne Verbindungen" Icon="swap-horizontal" HelpContext="Empty">
                <ParameterSeparator Id="%AID%_PS-nnn" Text="Interne Verbindungen (Spike)" UIHint="Headline" />
                <ParameterSeparator Id="%AID%_PS-nnn" Text="Layout dieser Applikation: %KLS_Layout% · KO-Nummer eingeben, der Text wird per ParameterCalculation aus der Tabelle im Skript ermittelt. 0 = nicht belegt." UIHint="Information" />
                <ParameterBlock Id="%AID%_PB-nnn" Name="Header" Inline="true" Layout="Grid">
                  <Rows><Row Id="%AID%_PB-nnn_R-1" Name="Row1" /></Rows>
                  <Columns>
                    <Column Id="%AID%_PB-nnn_C-1" Name="Col1" Width="4%" />
                    <Column Id="%AID%_PB-nnn_C-2" Name="Col2" Width="38%" />
                    <Column Id="%AID%_PB-nnn_C-3" Name="Col3" Width="38%" />
                    <Column Id="%AID%_PB-nnn_C-4" Name="Col4" Width="20%" />
                  </Columns>
                  <ParameterSeparator Id="%AID%_PS-nnn" Text="Nr" Cell="1,1" />
                  <ParameterSeparator Id="%AID%_PS-nnn" Text="Quelle (KO / Text)" Cell="1,2" />
                  <ParameterSeparator Id="%AID%_PS-nnn" Text="Ziel (KO / Text)" Cell="1,3" />
                  <ParameterSeparator Id="%AID%_PS-nnn" Text="Modus" Cell="1,4" />
                </ParameterBlock>
                {(NL + "  ").join(rows)}
                <ParameterSeparator Id="%AID%_PS-nnn" Text="" UIHint="HorizontalRuler" />
                <Button Id="%AID%_B-%TT%00001" Text="Verbindungen prüfen / reparieren" EventHandler="KLS_btnRepair" EventHandlerParameters="{{&quot;repair&quot;:1,&quot;layout&quot;:&quot;%KLS_Layout%&quot;}}" />
                <Button Id="%AID%_B-%TT%00002" Text="Nur prüfen" EventHandler="KLS_btnRepair" EventHandlerParameters="{{&quot;repair&quot;:0,&quot;layout&quot;:&quot;%KLS_Layout%&quot;}}" />
                {rr(pid(900))}
                {rr(pid(901))}
              </ParameterBlock>
              <choose ParamRefId="{ref(pid(901))}">
                <when test="1">
                  <ParameterBlock Id="%AID%_PB-nnn" Name="Diag" Text="Diagnose (Spike)" Icon="lan-connect" HelpContext="Empty">
                    <ParameterSeparator Id="%AID%_PS-nnn" Text="Trace LR = Calculation KO-Nr → Referenz/Text, Trace RL = Referenz → KO-Nr. Jeder Aufruf hängt einen Eintrag an. Hier sieht man, ob und welche Richtung die ETS beim Update ausführt." UIHint="Information" />
                    {(NL + "      ").join(diag)}
                  </ParameterBlock>
                </when>
              </choose>
            </Channel>
          </Dynamic>
        </ApplicationProgram>
      </ApplicationPrograms>
    </Manufacturer>
  </ManufacturerData>
</KNX>
'''

out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "KoLinkSpike.share.xml")
with open(out, "w", encoding="utf-8") as f:
    f.write(xml)
print("written", out, "memory bytes:", offset)
