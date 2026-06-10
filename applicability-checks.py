#!/usr/bin/env python3
"""applicability-checks.py — does this playbook apply to a repo?

Each @applicability("description") function returns True if its condition is
present. Run:  python3 applicability-checks.py <repo>  (exit 0 = applies)."""
import subprocess, sys

_CHECKS = []
def applicability(description):
    def deco(fn):
        _CHECKS.append((fn.__name__, description, fn)); return fn
    return deco

def _sh(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True).returncode == 0

@applicability("Detects repos using JUnit 4 imports, annotations, or dependencies")
def has_junit4_usage(repo):
    return _sh(f"grep -rqE 'import org\\.junit\\.(Before|After|BeforeClass|AfterClass|Test|Ignore|Rule|ClassRule|Assert|runner\\.RunWith|rules\\.|experimental\\.runners\\.Enclosed|runners\\.Parameterized|runners\\.Suite)' {repo} --include='*.java' || grep -rqE '<artifactId>junit</artifactId>|junit:junit|junit-vintage-engine|mockito-core' {repo} --include='pom.xml' || grep -rqE 'junit:junit|testImplementation.*junit' {repo} --include='build.gradle' --include='build.gradle.kts'")

if __name__ == "__main__":
    repo = sys.argv[1] if len(sys.argv) > 1 else "."
    results = [(n, d, fn(repo)) for n, d, fn in _CHECKS]
    for n, d, ok in results:
        print(("PASS" if ok else "FAIL") + f" {n}: {d}")
    applies = any(ok for _, _, ok in results)
    print(f"APPLIES={applies}")
    sys.exit(0 if applies else 1)
