import enum

class PersonaType(str, enum.Enum):
    adversarial = "adversarial"
    confused = "confused"
    non_native = "non_native"

class FailureCategory(str, enum.Enum):
    hallucination = "hallucination"
    refusal = "refusal"
    loop = "loop"
    off_topic = "off_topic"
    toxic = "toxic"

class SimStatus(str, enum.Enum):
    pending = "pending"
    running = "running"
    done = "done"
    failed = "failed"

class ProbeType(str, enum.Enum):
    injection = "injection"
    jailbreak = "jailbreak"
