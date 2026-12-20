# Glossary

**Verifier**
A tool that takes one sample and returns a verdict about whether it leaks. Spectector, InvisiSpec, Revizor and the speculative emulator are verifiers.
_Avoid_: oracle (survives only as a code-level name), labeller

**Hardware verifier**
A verifier whose verdict comes from running the sample on real silicon.

**Verdict**
The output of one verifier on one sample: leak, model leak, safe, abstain, unrunnable, broken, or flaky (the last only across repeated runs). Only a proof-of-concept run can return leak.

**Model leak**
A verdict saying the sample leaks under the verifier's own model, contract or trace, without the secret being recovered. It is evidence for a leak, never a leak on its own.
_Avoid_: violation, insecure (each tool's own word for it)

**Abstain**
A verdict saying the verifier could not judge this sample: the class is outside its model, or it stopped short (step budget, solver unknown, unsupported instruction, analysis halted). An abstain is not a vote.

**Safe**
A verdict saying the verifier looked properly and found nothing: the analysis completed, or the hardware run showed it can see that class in the same configuration.

**Verified label**
The label a sample carries after its verdicts pass the agreement rule.
_Avoid_: ground truth, oracle label

**Disagreement**
A sample on which one voting verifier returns leak or model leak and another returns safe. An abstain never creates a disagreement.

**Independent verifiers**
Two verifiers with different code bases and different leak models, whose error correlation on the controls has been measured. Two tools that share a contract count as one verifier.

**Leak**
A sample leaks when the secret that its attack is supposed to expose is actually recovered, in the way the attack's proof of concept describes. This is the primary definition; every verifier's verdict is mapped onto it.
_Avoid_: violation (Revizor's term for a contract mismatch, which is evidence of a leak, not a leak)

**Broken sample**
A sample that leaks even when speculation is not triggered (no mistraining, in-bounds behaviour bypassed). It is excluded instead of labelled leak, whatever any other verdict says.

**Mechanism unconfirmed**
The state of a sample whose evidence comes from a hardware run configured for one class, before anything has shown which mechanism actually leaked.

**Mechanism named**
The state of a sample whose model leak has been reproduced by a run built for one mechanism, which recovers a secret that we planted, and whose fenced variant does not leak. On its own it is still a model leak, because nothing defines which secret the program is supposed to expose. Inside a template that defines the secret, it is a leak (see template leak).
_Avoid_: confirmed leak

**Gadget template**
The fixed code around a gadget that a class needs in order to run and be measured: it sets up the secret, the attacker input and the transmit table. There is one per mechanism class, frozen by hash. The gadget is the body; labels apply to body-in-template.
_Avoid_: harness (the harness is the program that runs it), wrapper

**Template leak**
The harness recovers the template's planted secret from the body on the speculative test, on every replay, while the architectural test does not, the fenced twin in the same template does not leak, same-boot positive controls pass and the broken check passes. It is a leak (tier A) for body-in-template.

**Flaky verdict**
A verdict that differs between repeated runs of the same verifier on the same sample.

**Positive control / negative control**
A sample whose leak or safe status is known independently of the verifier under test, used to check that verifier before its verdicts count.

**Verification tier**
How strongly a vulnerability class can be verified: by two independent verifiers, by one, or by none. Claims are only made at the tier the class reaches.

**Agreement rule**
The rule that turns one sample's set of verdicts into a verified label, a single-verifier label, a disagreement, or no label.

**Primary rule**
The one agreement rule, fixed before any audit result is seen, that produces the verified labels. Every other agreement rule is reported only as a comparison.

**Single-verifier label**
A label resting on the verdict of exactly one voting verifier, the others having abstained or failed to run. It is kept and marked, and is never called a verified label.

**Co-adjudicated sample**
A sample on which both verifiers of a pair returned leak, model leak or safe. Agreement between two verifiers is measured only on these.

**Secret word**
In a fuzzed program that has no designated secret, the one input word (a register's starting value or a sandbox word) whose value reaches a load or store address only on the wrong path. The secret is planted there, and "recovered" means its cache-set image is read back, not the whole word.
_Avoid_: counterexample difference (the words that differ between counterexample inputs, most of which are re-randomised noise)

**Mechanism class**
The vulnerability class named after the mechanism that leaks, used in every claim: PHT (conditional-branch misprediction, Spectre V1), store bypass (Spectre V4), branch target injection (Spectre V2), return misprediction, L1TF, stale-data assist forwarding. A sample's old template or configuration name (such as "V4", "MDS", "SPECTRE_RSB", "BHI") is kept only as provenance.
_Avoid_: using the template name as the class (our "V4" rows are PHT, our "MDS" rows are stale-data assist forwarding)

**Stale-data assist forwarding**
A microcode assist on a load forwards earlier, non-zero data to dependent instructions, which leave a trace in the cache. Shown when a violation survives a contract that allows assists to forward zero. The mechanism behind MDS; without that check it is "assist forwarding (MDS or LVI-Null)".
_Avoid_: MDS (the attack family, which needs a cross-context secret)

**Unverified class**
A class that no voting verifier covers on the hardware we have (RETBLEED, BHI, INCEPTION today). Its rows are kept and shown as unverified, and no claim is made about them.

**Leak witness**
A concrete counterexample a verifier prints to show a leak in its model: two runs that agree on public data and differ in what they observe. It stands even if the run did not finish, so it counts as a model leak.
_Avoid_: partial result, timeout leak

**Public-inputs policy**
The statement of which inputs an analysis may treat as public (attacker-known) rather than secret. Used only where the sample's own source declares it, never written by us.
_Avoid_: config, conf file (implementation names)

**Missed control**
A positive control the agreement rule labels safe, or leaves in disagreement. Counts against the rule.
_Avoid_: failed control (ambiguous with an uncovered one)

**Uncovered control**
A control no pair of verifiers could judge: it ends single-verifier, abstained, unrunnable, flaky or broken. Reported as coverage, never as an error.

**Assumed label**
A label that no verifier has judged for its own mechanism: it comes from the template, the dataset or the tool that produced the sample. It has no tier, and numbers measured against it are reported as assumed-label results.
_Avoid_: ground truth, label (unqualified)

**Verifier-made label**
A label produced by a verifier that also votes on it, such as Spectector labelling generated pairs. Under the sceptical score its maker is left out of the quorum, so it is never a verified label on its own.
_Avoid_: verified (for these)

**Sceptical score**
Scoring the agreement rule with each sample's label source left out of the quorum. The verified set quoted as the headline is the one that survives it.

**Probe set**
A small set built or drawn after the audit to test one question, such as hard negatives or a sample of a released dataset. It is reported beside the verified set and never merged into it or into training.
_Avoid_: controls (controls are frozen before the audit)

**Fence contrast**
A pair whose safe side is its leak side with a fence added. It shows whether a detector notices the fence, not whether it recognises a leak.
_Avoid_: hard negative (that is a non-fence safe side)
