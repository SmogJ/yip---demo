# YIP Glossary

Product language for the Youth Impact Project. This glossary defines concepts, not implementation details.

| Term | Definition |
| --- | --- |
| **Event** | A YIP-organized live or recorded activity. An event may be free or subscription-gated. |
| **Learning content** | A lesson or media item, such as a recorded video. Each item may have its own access rule. |
| **Quiz/game** | An interactive learning or assessment activity. Under the current product direction, participation requires a subscription. |
| **Quiz window** | The configured period during which a participant may take or submit a quiz/game. It has an explicit start and end; it is not automatically calculated from an event's scheduled or actual end. |
| **Quiz occurrence** | One scheduled instance of a quiz/game. A weekly series is made up of separate occurrences, which may be copied from a previous setup. |
| **Attempt limit** | The maximum number of attempts a participant may make on one quiz occurrence. The administrator sets it; the default is one attempt. If multiple attempts are allowed, the highest score counts. |
| **Points** | The maximum value available for a quiz/game. Awarded points equal the participant's score divided by the maximum quiz score, multiplied by the configured maximum points, and rounded down to a whole point. |
| **Subscription** | One platform-wide membership that grants access to all quizzes/games. Plans, price, billing period, and active-status rules are undecided. It does not automatically unlock separately gated events or recorded content. |
| **Result reveal** | The point at which quiz outcomes become visible. Current direction: show the score after submission and reveal correct answers after the quiz window closes. |
| **Prize entry** | Eligibility to be considered for a prize campaign. It is not automatically the same as taking a quiz/game; the relationship between prize entry and subscription-required quizzes remains undecided. |
