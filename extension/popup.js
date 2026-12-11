document.addEventListener("DOMContentLoaded", async () => {
  const cfg = await chrome.storage.local.get(["githubOwner", "githubRepo", "githubBranch", "githubPat", "lastSync"]);
  document.getElementById("owner").value = cfg.githubOwner || "KSKeerthivasan";
  document.getElementById("repo").value = cfg.githubRepo || "LeetCode";
  document.getElementById("branch").value = cfg.githubBranch || "main";
  document.getElementById("pat").value = cfg.githubPat || "";
  if (cfg.lastSync) {
    document.getElementById("status").textContent = `Last sync: ${cfg.lastSync}`;
  }

  document.getElementById("save").addEventListener("click", async () => {
    await chrome.storage.local.set({
      githubOwner: document.getElementById("owner").value.trim(),
      githubRepo: document.getElementById("repo").value.trim(),
      githubBranch: document.getElementById("branch").value.trim() || "main",
      githubPat: document.getElementById("pat").value.trim(),
    });
    document.getElementById("status").textContent = "Saved!";
  });
});
