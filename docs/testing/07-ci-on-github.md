# Test 07 · CI on GitHub

> **Explains how it works:** [learn 06](../learn/06-automated-tests-and-ci.md)

## A. Find the checks

1. Open the repository on GitHub and click the **Actions** tab.
2. Find the latest **CI** run for the branch you're testing (for example `chore/code-structure`).
3. ✅ **Pass:** both jobs show a **green tick**: *Tests and Django checks* and *Secret scan*.
   ❌ **Fail:** a **red cross**. Click it, open the failed step, and copy the red lines to Claude.

## B. On a pull request

When a pull request is open, the checks appear near the bottom of the PR page. ✅ "All checks have passed" must show **before** you merge.

## C. The secret scan really scans

The secret scan job's log should end with `no leaks found`. It should also say it scanned all the commits in the history (about 60 or more).
