const SUBMISSION_DETAILS_QUERY = `
query submissionDetails($submissionId: Int!) {
  submissionDetails(submissionId: $submissionId) {
    code
    runtimeDisplay
    memoryDisplay
    timestamp
    question {
      questionFrontendId
      title
      titleSlug
      difficulty
      topicTags {
        name
      }
    }
  }
}
`;

window.addEventListener("message", async (event) => {
  if (event.source !== window || event.data?.type !== "LC_JAVA_SYNC_ACCEPTED") {
    return;
  }
  const submissionId = event.data.submissionId;
  try {
    const resp = await fetch("https://leetcode.com/graphql", {
      method: "POST",
      credentials: "include",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        query: SUBMISSION_DETAILS_QUERY,
        variables: { submissionId },
      }),
    });
    const json = await resp.json();
    const details = json?.data?.submissionDetails;
    if (!details || !details.code || !details.question) return;

    chrome.runtime.sendMessage({
      type: "PUSH_SUBMISSION",
      payload: details,
    });
  } catch (err) {
    console.error("[LC Java Sync] Failed to fetch submissionDetails:", err);
  }
});
