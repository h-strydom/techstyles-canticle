"""The one page of this first step, as text.

It is a string because files of an interface are refused until their checks exist. The screens in React replace it.
It holds no rule of the game: it shows what `Session` says.
"""

PAGE = """<!doctype html>
<meta charset="utf-8">
<title>Crucible</title>
<style>
  body { background: #16181c; color: #e8e6e1; font: 16px system-ui, sans-serif; margin: 2rem; }
  button { font: inherit; padding: .5rem 2rem; }
  #result { font-size: 2rem; margin: 1rem 0; }
  #error { color: #ff8a80; }
</style>
<h1>Crucible</h1>
<p><button id="play" disabled>Play</button>
  <label><input type="checkbox" id="short"> Short test battle</label></p>
<div id="result" role="status">Starting</div>
<p id="state"></p>
<p id="error" role="alert"></p>
<script>
  const texts = {
    "ready": ["Ready", "Press Play to make a battle."],
    "not seen": ["Waiting for the game",
      "In the game: Single Player, Scenario, choose SCENARIO and start it. Nothing counts until it reports."],
    "playing": ["In battle", "Last report at game second SECOND."],
    "won": ["You won", "Play makes the next battle."],
    "lost": ["You lost", "Play makes the next battle."],
    "no winner": ["No result", "The match ended without a winner. Nothing counts."],
  };
  const element = id => document.getElementById(id);
  function show(view) {
    const [result, state] = texts[view.outcome];
    element("result").textContent = result;
    element("state").textContent = state.replace("SCENARIO", view.scenario).replace("SECOND", view.second);
  }
  async function refresh() {
    if (!element("play").disabled) show(await window.pywebview.api.view());
    setTimeout(refresh, 1000);
  }
  window.addEventListener("pywebviewready", () => {
    element("play").disabled = false;
    element("play").addEventListener("click", async () => {
      element("play").disabled = true;
      element("result").textContent = "Making the battle";
      const view = await window.pywebview.api.play(element("short").checked);
      element("error").textContent = view.error;
      show(view);
      element("play").disabled = false;
    });
    refresh();
  });
</script>
"""
