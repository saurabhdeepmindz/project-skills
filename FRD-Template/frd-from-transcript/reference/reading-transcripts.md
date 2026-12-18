# Reading the transcript

**Strip the noise.** Speaker names, timestamps, "can you see my screen", stammers, scheduling
talk, connection trouble, side conversation. What survives is the requirement. Keep the
timestamp of what survives - it is cited in every requirement.

**Expect transcription errors.** Technical terms and names are mangled phonetically: "replace
globally" has come through as "invert globally", "direct to bin" as "direct to Vini",
"OOQ" as "O2" or "OQ". Interpret against context, the shared screen, and any source
workbook or slide in the project folder. Where a passage cannot be recovered, treat it as
truncated and log an issue - do not guess.

**Bilingual transcripts (`languages: hindi+english` or similar).** Indian client meetings
switch between Hindi and English mid-sentence; the English carries most technical nouns and
formulae, the Hindi carries the conditions, exceptions and reasons ("agar ... toh", "sirf",
"alag se", "wahi"). Treat both as source, equally. Rules:

- Capture the meaning, write the requirement in English. Translation is of sense, not of
  words: "PO number location ke saath mapped hoga" -> "the PO number shall be mapped to the
  location". Keep the client's own technical nouns as they said them (SOQ, MRN, ship list).
- Expect three forms of Hindi in one file: Devanagari, romanised ("char location"), and
  phonetic garbling by the transcription tool ("Agar a dealer Ki Char location hand" =
  "agar ek dealer ki char location hain" = "if a dealer has four locations"). Decode against
  context and the shared screen; the same garbling of a term is usually consistent within a
  session, so once decoded, apply it throughout.
- Where a term, formula, quantity or condition was stated in Hindi and the rendering matters,
  put the romanised original in the requirement's `source_text` ("Hindi: ...") so the client
  can verify the translation. Do not quote Hindi in the requirement text itself.
- Where the meaning cannot be settled - a negation you cannot place, a number you cannot
  hear, a sentence that trails off in Hindi - log a `Medium` open issue with the timestamp
  and the romanised wording, headed "Translation to confirm". Never guess a requirement from
  an unresolved Hindi passage.
- Blue analyst notes may say "stated in Hindi; translated" where it helps the reader judge
  confidence. Layman text is unaffected: it is written fresh in plain English either way.
- Record `languages` in `sessions[].languages` and mention the mix in the plan
  ("roughly 60% Hindi, 40% English; 3 passages to confirm").

**Playback captures.** A transcript may be a capture of someone replaying an earlier
recording on their own machine (one listed participant, a video player on screen). Attribute
the content to the original speakers, cite both timestamps where the original transcript is
available, and log a `Low` issue noting the source quality.

**Cross-read.** When a cleaner source exists - the original meeting transcript, the workbook
or deck that was on screen - verify every requirement against it and cite it. Text read off
a source document is black.

**Who said what.** Record speakers per session (`sessions[].speakers`), with the client's
presenter first. Requirements are the client's words; the vendor's clarifying questions are
not requirements unless the client confirmed the answer.

**Decisions vs brainstorming.** A conclusion the client states as settled is a requirement
plus a Decision issue. An idea raised and dropped is a rejected alternative on the
requirement it would have changed. An idea raised and left hanging is an open issue only.
