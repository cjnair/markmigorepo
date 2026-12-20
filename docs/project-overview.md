# Project overview

MarkMigo starts as a standalone Class 10 dataset for chapter, group and mixed practice. The original extraction project remains the archive for source documents and intermediate work.

Each subject has an MCQ master, written question files and an images directory. The [local portal](../README.md#start-the-portal) stores test accounts and attempts separately from these masters. No web server is needed for the [planner](group-planner.html).

The [migration manifest](audit/migration.json) lists source master hashes and maps paper IDs to the original practice file paths. These names and source PDF references identify archived inputs. They are never needed to load a question. The extraction CSV includes inactive papers for historical context. Only active rows contribute to the bank.
