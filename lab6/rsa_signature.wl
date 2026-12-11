(* 1. RSA Key Generation (n >= 3072 bits) *)
e = 65537;
p = RandomPrime[{2^1536, 2^1537}];
While[GCD[e, p - 1] != 1, p = RandomPrime[{2^1536, 2^1537}]];

q = RandomPrime[{2^1536, 2^1537}];
While[q == p || GCD[e, q - 1] != 1, q = RandomPrime[{2^1536, 2^1537}]];

n = p * q;
phi = (p - 1) * (q - 1);
d = PowerMod[e, -1, phi];

nBits = Length[IntegerDigits[n, 2]];
Print["p, q prime:     ", PrimeQ[p] && PrimeQ[q]];
Print["p != q:         ", p != q];
Print["n bit length:   ", nBits, " (>= 3072: ", nBits >= 3072, ")"];
Print["1 < e < phi:    ", 1 < e < phi];
Print["GCD(e, phi)==1: ", GCD[e, phi] == 1];
Print["e*d mod phi==1: ", Mod[e * d, phi] == 1];

(* 2. SHA-384 Hashing *)
m = Import["message.txt", "Text"];
hHex = Hash[m, "SHA384", "HexString"];
h = Hash[m, "SHA384", "Integer"];
Print["SHA-384 (hex):      ", hHex];
Print["SHA-384 (decimal):  ", h];
Print["Hex == Dec check:   ", FromDigits[hHex, 16] == h];
Print["h bit length:       ", Length[IntegerDigits[h, 2]]];
Print["0 <= h < n:         ", 0 <= h < n];

(* 3. Signing and Verification *)
S = PowerMod[h, d, n];
Print["Signature S bits:   ", Length[IntegerDigits[S, 2]]];

hVerify = Hash[m, "SHA384", "Integer"];
hRecovered = PowerMod[S, e, n];
Print["Valid signature:    ", hRecovered == hVerify];

(* 4. Negative Test *)
mTampered = m <> ".";
hTampered = Hash[mTampered, "SHA384", "Integer"];
Print["Tampered valid?:    ", hRecovered == hTampered];
