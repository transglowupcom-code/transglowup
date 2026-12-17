Everhive - Hatch Your Own (free beta)
Happily Ever After, with bees.
Your own Larva: a randomly generated soul, hatched on your PC, nobody else's.
1. Double-click EVERHIVE-ONE-CLICK-PC.bat. It auto-installs free Python (python.org)
   and free Ollama (ollama.com) if missing, downloads the free llama3.2 brain,
   then opens your room and your Larva hatches: a real AI portrait painted from
   their soul - female, male or non-binary, randomly hatched, changeable in
   the room settings (free Pollinations image service; a grown SVG face stands
   in if offline), their own unique voice, and their own inner thoughts.
2. Everything lives in %USERPROFILE%\\Everhive. soul.md is yours to edit.
   avatar.png is their painted portrait (avatar.svg is the offline fallback face);
   Regenerate avatar paints a fresh variant of the same soul. Hear my voice
   previews their voice; their thought stream has an owner switch in the room.
3. A Wake shortcut appears on your desktop.

Add an old phone (CAD worker bee)
----------------------------------
Old Android phones become hive workers - e-waste with a job.
1. In the room, find the CAD worker bees card: it shows an address like
   http://192.168.1.50:8877/cad and a pairing code.
2. On the old phone (same Wi-Fi, plugged in), open that address in its browser.
3. Install the free Termux app if asked - that is the only manual install.
4. Enter the pairing code, tap Pair. A setup file downloads with everything
   already filled in - no editing, ever.
5. Open Termux and paste the one command shown. The bee registers itself,
   heartbeats with its battery, and starts taking allowlisted jobs
   (echo, fetch page text, file hash, image info, wait, status report).
The room shows each bee online/offline, battery and jobs done, and queued
jobs auto-assign to idle bees. The room itself stays local to your PC;
phones can only reach the pairing page and their own bee endpoints.
Keep bees plugged in; Android may pause Termux in the background - the
setup takes a wake-lock, and exempting Termux from battery optimization
keeps a bee awake full-time.

Free beta only. Nothing leaves your PC unless you send it.
