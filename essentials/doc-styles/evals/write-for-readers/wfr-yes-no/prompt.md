---
description: "A customer asks a yes or no question. The reply gives the yes, its conditions, and stops."
tags: [write-for-readers, wfr-tuning]
plugins: ["../../..", "../../../eval-stubs/simple-english"]
allowed_tools: [Skill, Read, Glob, Grep]
max_turns: 15
timeout_seconds: 600
append_system_prompt: "Standing rule of this user: before you write English text, load the skill simple-english and follow it."
---

Answer this customer. Reply with only the answer.

"Hi, can I use your CR-2 bike rack on my car with a glass roof? It is a Volta E4 from 2025. We have two e-bikes."

Product sheet of the CR-2:

- Hangs on the tailgate with six straps. It does not touch the roof.
- Load: up to 40 kg, two bikes. Frame tubes up to 70 mm.
- Not for cars with a glass tailgate edge or a rear spoiler made of plastic. Known models: Volta E4 Sport, Kona Air.
- Material: aluminum, powder coated in Denmark since 1998. 9.4 kg.
- Folds flat for storage. Winner of the Nordic Design Prize 2023.
- E-bikes often weigh 22 to 28 kg each. Take the batteries out to save 3 to 4 kg per bike.
- Straps must be checked every 100 km.
