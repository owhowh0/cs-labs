(* 1. Domain Parameters and Key Generation *)
pEG = FromDigits[StringJoin[
  "323170060713110073001535134778251633624880571334890751745884",
  "34139269806834136210002792056362640164685458556357935330816928",
  "82902308057347262527355474246124574102620252791657297286270630",
  "03252634282131457669314142236542209411113486299916574782680342",
  "30553086349050635557712219187890332729569696129743856241741236",
  "23722519734640269185579776797682301462539793305801522685873076",
  "11975324364674758554607150438968449403661304976978128542959586",
  "59597567051283852132784468522925504568272879113720098931873959",
  "14337417583782600027803497319855206060753323412260325468408812",
  "0031105907484281003994966956119696956248629032338072839127039"
]];
g = 2;

x = RandomInteger[{2, pEG - 2}];
y = PowerMod[g, x, pEG];
Print["pEG prime:      ", PrimeQ[pEG]];
Print["pEG bit length: ", Length[IntegerDigits[pEG, 2]]];
Print["1 < x < pEG-1:  ", 1 < x < pEG - 1];
Print["0 < y < pEG:    ", 0 < y < pEG];

(* 2. SHA-256 Hashing *)
m = Import["message.txt", "Text"];
h256Hex = Hash[m, "SHA256", "HexString"];
h256 = Hash[m, "SHA256", "Integer"];
Print["SHA-256 (hex):      ", h256Hex];
Print["SHA-256 (decimal):  ", h256];
Print["Hex == Dec check:   ", FromDigits[h256Hex, 16] == h256];
Print["h256 bit length:    ", Length[IntegerDigits[h256, 2]]];
Print["0 <= h256 < pEG:    ", 0 <= h256 < pEG];

(* 3. Signing (fresh k with GCD(k, pEG - 1) == 1, s != 0) *)
s = 0;
While[s == 0,
  k = RandomInteger[{2, pEG - 2}];
  While[GCD[k, pEG - 1] != 1, k = RandomInteger[{2, pEG - 2}]];
  r = PowerMod[g, k, pEG];
  kInv = PowerMod[k, -1, pEG - 1];
  s = Mod[(h256 - x * r) * kInv, pEG - 1];
];
Print["GCD(k, pEG-1) == 1: ", GCD[k, pEG - 1] == 1];
Print["k*kInv mod(p-1)==1: ", Mod[k * kInv, pEG - 1] == 1];
Print["0 < r < pEG:        ", 0 < r < pEG];
Print["0 < s < pEG - 1:    ", 0 < s < pEG - 1];

(* 4. Verification and Negative Test *)
h256Verify = Hash[m, "SHA256", "Integer"];
rangeOK = (0 < r < pEG) && (0 < s < pEG - 1);
v1 = PowerMod[g, h256Verify, pEG];
v2 = Mod[PowerMod[y, r, pEG] * PowerMod[r, s, pEG], pEG];
Print["Valid signature:    ", rangeOK && (v1 == v2)];

mTampered = m <> ".";
h256Tampered = Hash[mTampered, "SHA256", "Integer"];
v1Tampered = PowerMod[g, h256Tampered, pEG];
Print["Tampered valid?:    ", rangeOK && (v1Tampered == v2)];
