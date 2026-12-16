# Studio Vidéo — moteurs et chef d'orchestre

Ce dépôt contient la couche qui décide **quel modèle génère quoi**, puis exécute la génération.

## Idée

Une demande en français arrive. Un premier modèle lit la demande et rend un plan :
tâche, moteur choisi, prompt traduit dans le format du moteur, durée, chaîne complète.
Le code exécute ensuite la chaîne, dans l'ordre.

Exemple : « une jeune femme présente une boutique et parle » devient
`qwen3tts` (voix française) → `longcat_avatar` (bouche + gestes) → `realesrgan` (netteté).

## Fichiers

- `models.json` : registre des moteurs, licence, VRAM minimale, commande type.
- `router.py` : lit la demande, choisit la chaîne, exécute.
- `requirements.txt`.

## Lancer

```bash
export OPENROUTER_API_KEY=...      # pour la compréhension de la demande
python router.py --demande "un commercant invite les clients a entrer dans sa boutique" --dossier ./sorties
```

Sans clé, le routeur fonctionne par règles (mots-clés) : c'est le mode de secours.

## Licences — ce qui est vendable

| Moteur | Licence | Vente |
|---|---|---|
| Wan 2.2 | Apache 2.0 | oui, sans condition |
| Kandinsky 5 Lite | MIT | oui |
| LongCat-Video-Avatar | MIT | oui |
| InfiniteTalk | Apache 2.0 | oui |
| MuseTalk | MIT | oui |
| Qwen3-TTS, Chatterbox, Piper | Apache 2.0 / MIT | oui |
| LTX-2.5 | communautaire | oui sous 10 M$ de revenus |
| HunyuanVideo 1.5 | Tencent | oui, mais interdit UE, R-U, Coree |
| Wav2Lip | non commercial | **non** |
| XTTS-v2, F5-TTS, YuE | non commercial | **non** |

## Ce que le matériel permet

- 16 Go (Kaggle T4) : Wan 2.2 5B, HunyuanVideo 1.5, Kandinsky Lite, MuseTalk, SadTalker, Qwen3-TTS.
- 24 Go (RTX 4090 ou location a l'heure) : + LTX-2.5, LongCat-Video-Avatar.
- En dessous de 24 Go, une personne qui parle avec gestes passe par MuseTalk, plus rapide mais moins nette.

## Ordre de mise en route

1. Wan 2.2 : un clip muet, pour valider la chaîne.
2. Qwen3-TTS : une phrase en français.
3. MuseTalk : la même photo qui prononce cette phrase.
4. Passage a 24 Go seulement si le rendu convainc : LongCat pour les gestes, LTX-2.5 pour le son natif.
