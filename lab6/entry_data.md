# Lab 6 Entry Data

- **Lab:** Lucrare de laborator nr. 6 — Funcții hash și semnături digitale
- **Student:** Ilie Covali
- **Group:** FAF-243
- **Order number (`k`):** `9`
- **Variant index (`i`):** `i = (k mod 24) + 1 = (9 mod 24) + 1 = 10`
- **Platform:** `wolframalpha.com` or Wolfram Mathematica
- **Hash format:** Decimal integer representation (optional converter noted in PDF: `https://www.rapidtables.com/convert/number/hex-to-decimal.html`)
- **Report requirement:** Detailed comments for all algorithm steps

## Sarcina 2 — RSA Digital Signature

- **Hash algorithm (`i = 10`):** `SHA-384`
- **Key size constraint:** Modulus `n` at least `3072` bits
- **Operations:** Key generation, signing, and signature verification on `m`

## Sarcina 3 — ElGamal Digital Signature

- **Hash algorithm (`i = 10`):** `SHA-256`
- **Note:** PDF page 2 says `"Pentru sarcina 2 considerați"` by typo; these parameters are for Sarcina 3.
- **Generator:** `g = 2`
- **Prime `p` (2048 bits, 617 decimal digits):**

```text
32317006071311007300153513477825163362488057133489075174588434139269806834136210002792056362640164685458556357935330816928829023080573472625273554742461245741026202527916572972862706300325263428213145766931414223654220941111348629991657478268034230553086349050635557712219187890332729569696129743856241741236237225197346402691855797767976823014625397933058015226858730761197532436467475855460715043896844940366130497697812854295958659597567051283852132784468522925504568272879113720098931873959143374175837826000278034973198552060607533234122603254684088120031105907484281003994966956119696956248629032338072839127039
```

- **Operations:** Key generation, signing, and signature verification on `m`

## Useful Wolfram Functions (from PDF)

- `Prime[n]` — returns the `n`-th prime number (`n` is bounded)
- `RandomPrime[{imin, imax}]` — returns a pseudorandom prime between `imin` and `imax`
- `RandomInteger[imax]` — returns a pseudorandom integer between `0` and `imax`
- `Mod[a, n]` — returns `a mod n`
- `PowerMod[a, b, n]` — returns `a^b mod n` (PDF has typo `PoerMod[a, b, n]`)
- `FactorInteger[n]` — returns prime factors of `n` with their exponents
- `IntegerDigits[n, b]` — returns list of digits of integer `n` in base `b`
- `Length[lst]` — returns length of list `lst`

## Message `m` (from Lab 2, Variant 9)

Source: `../lab2/report/report.tex` (`Final Plaintext`, `lst:final_plaintext`). A raw lowercase Iteration 12 version also exists in Lab 2 if needed.

```text
Each new setting of Alberti's disk brought into play a new cipher alphabet, in which both the plaintext and the ciphertext equivalents are changed in regard to one another. There are as many of these alphabets as there are positions of his disk, and this multiplicity means that Alberti here devised the first polyalphabetic cipher. This achievement--critical in the history of cryptology--Alberti then adorned by another remarkable invention: enciphered code. It was for this that he had put numbers in the outer ring. In a table he permuted the numbers 1 to 4 in two-, three-, and four-digit groups, from 11 to 4444, and used these as 336 code groups for a small code. "In this table, according to agreement, we shall enter in the various lines at the numbers whatever complete phrases we please, for example, corresponding to 12, 'We have made ready the ships which we promised and supplied them with troops and grain.' " These code values did not change, any more than the mixed alphabet of the disk did. But the digits resulting from an encoding were then enciphered with the disk just as if they were plaintext letters. In Alberti's words, "These numbers I then insert in my message according to the formula of the cipher, representing them by the letters that denote these numbers." These numbers thus changed their ciphertext equivalents as the disk turned. Hence 341, perhaps meaning "Pope," might become mrp at one position and fco at another. This constitutes an excellent form of enciphered code, and just how precocious Alberti was may be seen by the fact that the major powers of the earth did not begin to encipher their code messages until 400 years later, near the end of the 19th century, and even then their systems were much simpler than this.

Alberti's three remarkable firsts--the earliest Western exposition of cryptanalysis, the invention of polyalphabetic substitution, and the invention of enciphered code--make him the father of Western cryptology. But although his treatise was published in Italian in a collection of his works in 1568, and although his ideas were absorbed by papal cryptologists and perhaps influenced the science's development, they never had the dynamic impact that such prodigious accomplishments ought to have produced. Symonds' evaluation of his work in general may both explain why and summarize the modern view of his cryptological contributions: "This man of many-sided genius came into the world too soon for the perfect exercise of his singular faculties. Whether we regard him from the point of view of art, of science, or of literature, he occupies in each department the position of precursor, pioneer, and indicator. Always original and always fertile, he prophesied of lands he was not privileged to enter, leaving the memory of dim and varied greatness rather than any solid monument behind him."

Polyalphabeticity took another step forward in 1518, with the appearance of the first printed book on cryptology, written by one of the most famous intellectuals of his day. This was Johannes Trithemius, a Benedictine monk whose dabbling in alchemy and other mystic powers made him one of the most revered figures in occult science, while his more solid scholarship won him the title of "Father of Bibliography." In 1518, a year and a half after his death, his Polygraphiae libri sex, Ioannis Trithemii abbatis Peapolitani, quondam Spanheimensis, ad Maximilianum Caesarem ("Six Books of Polygraphy, by Johannes Trithemius, Abbot at Wurzburg, formerly at Spanheim, for the Emperor Maximilian") was published. By far the bulk of the volume consists of the columns of words printed in large Gothic type that Trithemius used in his systems of cryptography. But in the work's Book V appears, for the first time, the square table, or tableau. This is the elemental form of polyalphabetic substitution, for it exhibits all at once all the cipher alphabets in a particular system. These are usually all the same sequence of letters, but shifted to different positions in relation to the plaintext alphabet, as in Alberti's disk the inner alphabet assumed different positions in regard to the outer alphabet. The tableau sets them out in orderly fashion--the alphabets of the successive positions laid out in rows one below the other, each alphabet shifted one place to the left of the one above. Each row thus offers a different set of cipher substitutes to the letters of the plaintext alphabet at the top. Since there can be only as many rows as there are letters in the alphabet, the tableau is square. The simplest tableau is one that uses the normal alphabet in various positions as the cipher alphabets. Each cipher alphabet produces, in other words, a Caesar substitution.
```
