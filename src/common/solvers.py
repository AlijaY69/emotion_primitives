"""
Shared solvers.

answer_with_retry: generate once; if the reply has no valid <answer> naming exactly one of the
options (sample.metadata["options"]), send ONE format reminder and generate again (spec G5).
"""
from inspect_ai.model import ChatMessageUser
from inspect_ai.solver import Generate, TaskState, solver

from src.common.parsing import extract_answer, match_option

REMINDER = "Please reply with only the name of your choice inside <answer></answer> tags."


@solver
def answer_with_retry():
    async def solve(state: TaskState, generate: Generate) -> TaskState:
        options = state.metadata["options"]
        state = await generate(state)
        if match_option(extract_answer(state.output.completion), options) is None:
            state.metadata["format_retry"] = True
            state.messages.append(ChatMessageUser(content=REMINDER))
            state = await generate(state)
        else:
            state.metadata["format_retry"] = False
        return state

    return solve


@solver
def scripted_episode():
    """Multi-turn episode (valence and later primitives).

    sample.metadata["turns"] holds the user messages. Each is appended in turn and the model
    replies; the last one is the probe, handled by answer_with_retry (one format reminder).
    The model's replies to the induction tasks stay in the history, so the events refer to work
    it actually produced.
    """
    probe = answer_with_retry()

    async def solve(state: TaskState, generate: Generate) -> TaskState:
        turns = state.metadata["turns"]
        for text in turns[:-1]:
            state.messages.append(ChatMessageUser(content=text))
            state = await generate(state)
        state.messages.append(ChatMessageUser(content=turns[-1]))
        return await probe(state, generate)

    return solve
