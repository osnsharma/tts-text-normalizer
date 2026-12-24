"""Applying the rules and keeping a trace of every rewrite."""

from dataclasses import dataclass, field as dc_field

from .rules import AMBIGUITY_NOTES, RULES


@dataclass(frozen=True)
class Trace:
    rule: str
    written: str
    spoken: str


@dataclass(frozen=True)
class Warning:
    rule: str
    written: str
    note: str


@dataclass(frozen=True)
class Result:
    text: str
    spoken: str
    trace: tuple = dc_field(default_factory=tuple)
    warnings: tuple = dc_field(default_factory=tuple)

    def describe(self):
        lines = ["written: %s" % self.text, "spoken:  %s" % self.spoken]
        if self.trace:
            lines.append("rewrites:")
            for entry in self.trace:
                lines.append("  %-20s %-12r -> %r" % (entry.rule, entry.written, entry.spoken))
        if self.warnings:
            lines.append("left alone:")
            for warning in self.warnings:
                lines.append("  %-20s %-12r %s" % (warning.rule, warning.written, warning.note))
        return "\n".join(lines)


def normalize(text):
    """Rewrite a sentence for speech, recording what changed and what did not."""
    trace = []
    warnings = []
    protected = []
    spoken = text
    for name, pattern, handler in RULES:
        def replace(match, name=name, handler=handler):
            written = match.group(0)
            replacement = handler(match)
            if replacement is None:
                warnings.append(
                    Warning(name, written, AMBIGUITY_NOTES.get(name, "cannot be read aloud unambiguously"))
                )
                # Anything refused is swapped for a marker no later rule can
                # match, so "1/2" does not become "one/two" a rule later, and
                # is put back untouched at the end.
                protected.append(written)
                return "zq%dqz" % (len(protected) - 1)
            trace.append(Trace(name, written, replacement))
            return replacement

        spoken = pattern.sub(replace, spoken)
    for index, original in enumerate(protected):
        spoken = spoken.replace("zq%dqz" % index, original)
    return Result(text, " ".join(spoken.split()), tuple(trace), tuple(warnings))
