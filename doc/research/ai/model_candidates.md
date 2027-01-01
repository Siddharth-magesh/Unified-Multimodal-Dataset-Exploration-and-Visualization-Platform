# Where AI might help

Use a model when it improves a named user decision over a simpler approach. Keep counts, permissions, evidence and source identity independently verifiable. These names are investigation starting points. No model is selected, downloaded or approved to receive data.

| User task | First comparison without a new model | Candidates to investigate | Main reason to reject a candidate |
| --- | --- | --- | --- |
| Find datasets described in other words | Search names, descriptions and tags by keyword. | Text embeddings from [multilingual E5](https://huggingface.co/intfloat/multilingual-e5-base), [BGE-M3](https://huggingface.co/BAAI/bge-m3) or a hosted embedding service | Useful results disappear for a language or private text would have to leave an approved location. |
| Match captions and images | Use supplied pairs, labels and filenames. | [CLIP](https://github.com/openai/CLIP) or [SigLIP](https://huggingface.co/google/siglip-base-patch16-224) for image and text similarity | Similar-looking images are repeatedly mistaken for the same object or class. |
| Search speech and recordings | Search supplied transcripts, time markers and tags. | [Whisper](https://github.com/openai/whisper) for transcription, [CLAP](https://github.com/LAION-AI/CLAP) for sound and text similarity | Speech errors, background sound or rights make the output misleading or unsafe. These tools answer different questions. |
| Explore groups and unusual examples | Compare distributions, simple ranges and known labels. | [scikit-learn](https://scikit-learn.org/stable/) methods for clustering, reducing dimensions and flagging unusual points | Results depend heavily on which fields are included or wrongly classify a rare valid group as an error. |
| Explain a result or suggest relevant evidence | Offer direct links, calculated facts and fixed answer formats. | A locally hosted instruction model such as [Qwen](https://huggingface.co/Qwen), compared with an approved hosted language model | Wrong numbers, invented sources, unapproved data transfer or poor handling of missing evidence. |

## Decide what a model is allowed to see

Start with public, permitted descriptions or invented examples. Evaluate a model on raw records only when the task requires it and the [data review](../../data/rights_and_privacy.md) allows that exact use. Treat generated representations and outputs as potentially sensitive too.

Local processing can reduce external transfers but requires suitable hardware, updates and an approved model license. A hosted service can reduce maintenance but introduces transfer, retention, pricing and availability questions. Compare both under the same task, including the option to use neither.

## Record a model choice

Identify exact model, version, publisher, license, allowed uses, languages and data types, known weaknesses, hardware, provider region, retention, costs and replacement plan. Check terms for both model weights and service use. Re-evaluate before changing versions. Do not assume a family name identifies an approved model.

Use the [evaluation process](evaluation.md) before recommending a model. Training a new model, adapting one to private records or generating labels for release would each need a separate case.
