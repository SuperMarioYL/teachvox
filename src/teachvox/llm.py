"""OpenAI-compatible client — m3, not implemented in v0.1.0.

m3 will talk to a user-configured ``base_url`` (DeepSeek, 通义, a local vLLM…)
and read the key from an environment variable only. This build ships no key,
sends no request and has no default endpoint; ``openai`` is declared as a
dependency because the m3 wiring lands in this module.
"""
