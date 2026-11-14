# First small Python and NumPy exercise

This is an unfinished learning scaffold, not an implementation achievement. The supplied tests are acceptance examples. They are expected to fail with NotImplementedError until you implement the functions. No result has been entered in your progress record.

1. Ask the Foundations tutor to guide F001. Check your installed Python and choose a local environment first.
2. Hand-trace [1,2] dot [3,4]. Explain each multiplication and the final sum.
3. Implement only dot_product. Trace its loop and one invalid input.
4. From this directory run `python -m unittest test_vector_ops.VectorTests.test_small_hand_trace`. A failing assertion is useful debugging evidence.
5. Add the empty, negative and unequal-length checks. For F003 install a compatible NumPy version in the chosen environment, record the actual version, and implement numpy_dot.
6. Run `python -m unittest test_vector_ops -v`. Retain actual output. Explain a changed input and implement one new requirement with the help recorded.

The builder runtime has Python3.12 and NumPy2.3.5. That is a builder observation, not a fact about your own environment or a guarantee that the exercise has been run. Choose compatible versions after checking yours. Save a dependency/environment record with your actual run. No GPU is needed.

Use templates/concept-note.md for your explanation and templates/session-handoff.md for the five outcomes. A later independent variation is separate from the guided first implementation.
