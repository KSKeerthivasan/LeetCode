const DIFFICULTY_MAP = {
  Easy: "easy",
  Medium: "med",
  Hard: "hard",
};

function normalizeCode(code) {
  const lines = code.replace(/\r\n/g, "\n").replace(/\r/g, "\n").split("\n");
  const stripped = lines.map((l) => l.replace(/\s+$/, ""));
  while (stripped.length > 0 && stripped[stripped.length - 1] === "") {
    stripped.pop();
  }
  return stripped.length > 0 ? stripped.join("\n") + "\n" : "";
}

async function sha256Hex(text) {
  const buf = new TextEncoder().encode(text);
  const digest = await crypto.subtle.digest("SHA-256", buf);
  return Array.from(new Uint8Array(digest))
    .map((b) => b.toString(16).padStart(2, "0"))
    .join("");
}

function formatProblemDir(questionId, titleSlug) {
  const qid = String(parseInt(String(questionId).trim(), 10)).padStart(4, "0");
  const slug = titleSlug.trim().toLowerCase().replace(/[^a-z0-9-]+/g, "-").replace(/^-+|-+$/g, "");
  return `${qid}-${slug}`;
}

function formatIstIso(unixTimestamp) {
  const ms = Number(unixTimestamp) * 1000 + 5.5 * 3600 * 1000;
  return new Date(ms).toISOString().replace(/\.\d{3}Z$/, "+05:30");
}

function renderProblemReadme({ questionId, title, titleSlug, difficulty, topicTags, runtime, memory, solvedAtIst }) {
  const qid = parseInt(String(questionId).trim(), 10);
  const url = `https://leetcode.com/problems/${titleSlug}/`;
  const tagsMd = topicTags.length ? topicTags.map((t) => `\`${t}\``).join(", ") : "`Uncategorized`";
  const tagsBold = topicTags.length ? topicTags.map((t) => `**${t}**`).join(", ") : "**Uncategorized**";
  const tagsComment = topicTags.length ? topicTags.join(", ") : "Uncategorized";

  return (
    `# ${qid}. ${title}\n\n` +
    `- **Problem:** [${qid}. ${title}](${url})\n` +
    `- **Difficulty:** ${difficulty}\n` +
    `- **Topic Tags:** ${tagsMd}\n` +
    `- **Language:** Java\n` +
    `- **Runtime:** ${runtime || "N/A"}\n` +
    `- **Memory:** ${memory || "N/A"}\n` +
    `- **Solved At (IST):** ${solvedAtIst}\n\n` +
    `## Approach & Methods\n` +
    `<!-- Tags: ${tagsComment} -->\n` +
    `This solution uses the techniques tagged for this problem: ${tagsBold}.\n`
  );
}

function toBase64Utf8(str) {
  const bytes = new TextEncoder().encode(str);
  let bin = "";
  bytes.forEach((b) => { bin += String.fromCharCode(b); });
  return btoa(bin);
}

function fromBase64Utf8(b64) {
  const bin = atob(b64.replace(/\n/g, ""));
  const bytes = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) bytes[i] = bin.charCodeAt(i);
  return new TextDecoder().decode(bytes);
}

async function ghGetFile(owner, repo, branch, path, pat) {
  const url = `https://api.github.com/repos/${owner}/${repo}/contents/${path}?ref=${encodeURIComponent(branch)}`;
  const resp = await fetch(url, {
    headers: {
      Authorization: `Bearer ${pat}`,
      Accept: "application/vnd.github+json",
    },
  });
  if (resp.status === 404) return null;
  if (!resp.ok) throw new Error(`GitHub GET ${path} failed: ${resp.status}`);
  return resp.json();
}

async function ghPutFile(owner, repo, branch, path, content, message, sha, pat) {
  const url = `https://api.github.com/repos/${owner}/${repo}/contents/${path}`;
  const body = {
    message,
    content: toBase64Utf8(content),
    branch,
    ...(sha ? { sha } : {}),
  };
  const resp = await fetch(url, {
    method: "PUT",
    headers: {
      Authorization: `Bearer ${pat}`,
      Accept: "application/vnd.github+json",
      "Content-Type": "application/json",
    },
    body: JSON.stringify(body),
  });
  return resp;
}

async function pushWithRetry(owner, repo, branch, path, newContent, message, pat, isSolution) {
  for (let attempt = 0; attempt < 2; attempt++) {
    const existing = await ghGetFile(owner, repo, branch, path, pat);
    if (isSolution && existing?.content) {
      const existingHash = await sha256Hex(normalizeCode(fromBase64Utf8(existing.content)));
      const incomingHash = await sha256Hex(newContent);
      if (existingHash === incomingHash) {
        return "skipped";
      }
    }
    const resp = await ghPutFile(owner, repo, branch, path, newContent, message, existing?.sha, pat);
    if (resp.status === 409 && attempt === 0) {
      continue; // Concurrent push conflict -> re-fetch sha & retry once
    }
    if (!resp.ok) {
      const errText = await resp.text();
      throw new Error(`GitHub PUT ${path} failed (${resp.status}): ${errText}`);
    }
    return existing ? "updated" : "added";
  }
  return "skipped";
}

chrome.runtime.onMessage.addListener((msg) => {
  if (msg?.type !== "PUSH_SUBMISSION") return;
  (async () => {
    const cfg = await chrome.storage.local.get(["githubPat", "githubOwner", "githubRepo", "githubBranch"]);
    const pat = cfg.githubPat;
    const owner = cfg.githubOwner || "KSKeerthivasan";
    const repo = cfg.githubRepo || "LeetCode";
    const branch = cfg.githubBranch || "main";
    if (!pat) {
      console.warn("[LC Java Sync] GitHub PAT not configured in extension popup.");
      return;
    }

    const details = msg.payload;
    const q = details.question;
    const diffFolder = DIFFICULTY_MAP[q.difficulty] || "med";
    const probDir = formatProblemDir(q.questionFrontendId, q.titleSlug);
    const basePath = `${diffFolder}/${probDir}`;

    const normCode = normalizeCode(details.code);
    const solResult = await pushWithRetry(
      owner,
      repo,
      branch,
      `${basePath}/Solution.java`,
      normCode,
      `Sync ${probDir} (Java) - ${details.runtimeDisplay}, ${details.memoryDisplay}`,
      pat,
      true
    );

    if (solResult !== "skipped") {
      const readme = renderProblemReadme({
        questionId: q.questionFrontendId,
        title: q.title,
        titleSlug: q.titleSlug,
        difficulty: q.difficulty,
        topicTags: (q.topicTags || []).map((t) => t.name),
        runtime: details.runtimeDisplay,
        memory: details.memoryDisplay,
        solvedAtIst: formatIstIso(details.timestamp),
      });
      await pushWithRetry(
        owner,
        repo,
        branch,
        `${basePath}/README.md`,
        readme,
        `Update ${probDir} README.md`,
        pat,
        false
      );
    }

    await chrome.storage.local.set({
      lastSync: `${probDir}: ${solResult} (${new Date().toLocaleTimeString()})`,
    });
  })().catch(async (err) => {
    console.error("[LC Java Sync]", err);
    await chrome.storage.local.set({ lastSync: `Error: ${err.message}` });
  });
});
