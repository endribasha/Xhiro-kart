# Prompt per rifare la grafica 3D di Xhiro Kart con Blender

> **Superato in parte (22/12/2026)**: niente più Meshy né ChatGPT. Le piste si fanno con gli script Blender, una alla volta: la prima è Berat (`tools/blender/berat/`).

Da mandare uno alla volta, in ordine. Passa al successivo solo quando il risultato ti piace.

## 0. Riferimenti per i modelli 3D (da incollare in ChatGPT, nella chat dei piloti)

```
Now I need clean reference images to build real 3D models. Start only with SKËNDERBEU. Create 4 separate square images:

1. The PILOT alone, no kart: full body, sitting in a driving position with both arms forward as if holding a steering wheel (no wheel visible), front view.
2. The same pilot, same pose, exact side view.
3. The KART alone, empty, no driver, no wheels, three-quarter front view.
4. The same kart, no wheels, exact side view.

Same design, face, clothes and colors as the image of this pilot on his kart. Plain light grey background, flat even studio light, no shadows, no rays, no glow, no text. Everything fully visible, nothing cut off. Clear separate shapes: beard, hair and cape must not merge with the arms or the body.
```

Poi crea i due modelli con Meshy (pilota e kart), scaricali in GLB con la texture alla massima qualità e mandameli.

## 1. Preparare il gioco a una grafica più ricca

```
Lavora su Xhiro Kart, ramo ruote-luci. Leggi CLAUDE.md e docs/prompt-blender.md.
Oggi tutto il gioco sta in un solo file da 18 MiB e il limite è 25 MiB per file. Dividilo: la pagina iniziale leggera, poi un file per ogni pilota e uno per ogni pista, caricati solo quando servono per la gara, con una barra di caricamento. Ogni file sotto 25 MiB.
Prevedi due versioni di ogni modello: ricca per PC, leggera per telefono e TV, scelta in automatico.
Non cambiare guida, fisica, comandi, menu, salvataggi, codici dei piloti, pubblicità e modalità TV.
Prima misura e poi rimisura: tempo di avvio, tempo per entrare in gara, peso scaricato, triangoli. Prova gara, coppa, prova a tempo e TV con i telefoni.
Mostrami i numeri prima e dopo. Non pubblicare sul sito.
```

## 2. Un pilota campione: Skënderbeu

```
Ti allego i GLB di Skënderbeu (pilota e kart separati) e la sua illustrazione docs/arte/kart/15-skenderbeu.webp.
Con Blender costruisci il nuovo Skënderbeu del gioco, il più vicino possibile all'illustrazione:
- pulisci la forma e riduci i triangoli senza perdere viso, elmo e barba; i dettagli fini vanno nelle texture (rilievo, metallo, ruvidità, ombre morbide)
- oro che riflette, vernice lucida, stoffa e barba opache
- scheletro semplice: le braccia seguono il volante, la testa guarda verso la curva, il corpo si piega in derapata, esulta quando vince
- ruote separate e rotonde come nell'illustrazione, che girano e sterzano
- versione ricca (circa 30.000 triangoli) e versione leggera (circa 8.000)
Dimensioni, peso e velocità in gara restano uguali.
Fammi vedere, affiancati: illustrazione, modello di oggi, modello nuovo, tutti dalla stessa angolazione e poi in gara a Tirana e a Berat. Dimmi con sincerità che cosa non somiglia ancora. Fermati qui: decido io se fare gli altri.
```

## 3. Una pista campione: Berat

```
Con Blender rifai la grafica della pista di Berat. Il tracciato, le misure della strada, i salti, le scorciatoie e gli urti devono restare identici: cambia solo quello che si vede.
Guarda come riferimento il dipinto di Berat che usiamo nella scelta della città, e cerca foto della città vera per le proporzioni.
Voglio:
- case ottomane bianche vere, almeno 6 modelli diversi, con finestre incassate, cornici di legno, tetti di coppi e comignoli
- castello, ponte di Gorica, fiume, minareto, muretti, lampioni, botteghe, alberi e colline con forme curate
- strada e bordi con pietra e asfalto credibili, sporco e usura
- luce calcolata in Blender e salvata nelle texture, con ombre morbide sotto tetti, archi e alberi
- pubblico più vario e animato, senza telefoni in mano e senza droni
Modelli solo fatti da te: niente modelli di altri autori.
Fammi vedere 6 punti della pista, prima e dopo, dalla stessa telecamera di gara, e i numeri di peso e triangoli per PC e telefono. Fermati qui: decido io se fare le altre.
```

## 4. Tutti gli altri piloti (dopo il sì a Skënderbeu)

```
Skënderbeu va bene. Usa lo stesso procedimento per questi piloti: [nomi]. Ti allego i loro GLB.
Lavora a gruppi di 3. Per ogni gruppo mostrami illustrazione, modello nuovo e pilota in gara. Tutti devono sembrare della stessa serie: stessa grandezza della testa, stessi materiali, stessa luce.
Baba Tomor ha la slitta senza ruote. Nënë Tereza sempre con rispetto: niente smorfie e niente cadute ridicole. Teto Ollga ha i bigodini, come nel suo ritratto.
```

## 5. Tutte le altre piste (dopo il sì a Berat)

```
Berat va bene. Porta allo stesso livello queste piste: [nomi]. Una alla volta.
Ogni città deve riconoscersi al primo sguardo dai suoi monumenti e dai suoi colori, non solo dal nome: usa i dipinti della scelta città e foto dei luoghi veri. Riusa i pezzi comuni (strada, muretti, alberi, pubblico), ma non le case tipiche di un'altra città.
Tracciati e urti identici. Per ognuna mostrami 6 punti, prima e dopo, con peso e triangoli.
```

## 6. Oggetti, effetti e atmosfera

```
Rifai con Blender i 13 oggetti del gioco nello stesso stile dei nuovi piloti. Poi migliora gli effetti: scintille della derapata, fiamme del turbo, polvere, fulmini, fuoco della Kuçedra, scudi e ognuno dei 18 superpoteri.
Ogni oggetto e ogni effetto deve capirsi in mezzo secondo anche su un telefono, senza coprire la strada.
Aggiungi una presentazione di 3 secondi prima della gara e un podio curato, con i primi tre che esultano.
Mostrami ogni oggetto da vicino e in gara.
```

## 7. Controllo finale

```
Fai un controllo completo di Xhiro Kart come se fossi un giocatore esigente: tutte le 14 piste, tutti i 18 piloti, gara, coppa, tempo, boss e TV con 2 telefoni.
Cerca cose che attraversano il terreno, buchi, texture sfocate, luci sbagliate, scatti, testi tagliati, errori. Correggi quello che trovi e riprova.
Preparami un link di prova per il mio PC, il mio telefono e la mia TV, con il numero di fotogrammi al secondo visibile. Dammi un elenco breve di ciò che è a posto e di ciò che non lo è. Pubblica sul sito solo quando ti scrivo "pubblica".
```
