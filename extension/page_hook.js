// Runs in MAIN world on leetcode.com/problems/* to detect Accepted Java submission checks.
(function () {
  const origFetch = window.fetch;
  const seenSubmissionIds = new Set();

  window.fetch = async function (...args) {
    const response = await origFetch.apply(this, args);
    try {
      const url = typeof args[0] === "string" ? args[0] : args[0]?.url || "";
      const match = url.match(/\/submissions\/detail\/(\d+)\/check\//);
      if (match) {
        const submissionId = match[1];
        const cloned = response.clone();
        cloned.json().then((data) => {
          if (
            data &&
            data.state === "SUCCESS" &&
            data.status_msg === "Accepted" &&
            String(data.lang || "").toLowerCase() === "java" &&
            !seenSubmissionIds.has(submissionId)
          ) {
            seenSubmissionIds.add(submissionId);
            window.postMessage(
              { type: "LC_JAVA_SYNC_ACCEPTED", submissionId: Number(submissionId) },
              "*"
            );
          }
        }).catch(() => {});
      }
    } catch (_) {}
    return response;
  };
})();
