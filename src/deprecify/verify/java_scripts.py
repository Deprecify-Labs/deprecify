"""The shell and build scripts the Java toolchain runs in the sandbox."""

from __future__ import annotations

from deprecify.verify.runner import OUT

AGENT = (
    f"export JAVA_TOOL_OPTIONS=-javaagent:$PWD/{OUT}/jacoco/agent.jar="
    f"destfile=$PWD/{OUT}/jacoco.exec"
)  # absolute: Gradle's daemon runs elsewhere
MISS = "-Dtest=DeprecifyPlaceholder -Dsurefire.failIfNoSpecifiedTests=false -DfailIfNoTests=false"
PLACEHOLDER = "public class DeprecifyPlaceholder {}\n"  # no tests: surefire fetches its runner
FETCH = """allprojects {
  tasks.register("deprecifyFetch") {  // downloads every jar the tests need, runs nothing
    doLast {
      ["compileClasspath", "runtimeClasspath", "testCompileClasspath", "testRuntimeClasspath"]
        .collect { configurations.findByName(it) }.findAll { it != null }.each { it.resolve() }
    }
  }
}
"""
BUILDS = {  # setup (online), tests (offline), compiled classes, JUnit reports; {g}: gradle
    "maven": (f"mvn -B -q test-compile && mvn -B -q surefire:test {MISS}",
              "mvn -B -o -q test -Dmaven.test.failure.ignore=true",
              "target/classes", "**/target/surefire-reports/TEST-*.xml"),
    "gradle": (f"{{g}} --no-daemon -q --init-script {OUT}/fetch.gradle testClasses deprecifyFetch",
               "{g} --no-daemon --offline -q test --continue",
               "build/classes/java/main", "**/build/test-results/test/*.xml"),
}  # fmt: skip
REPORT = (  # JaCoCo's XML report, made in the container from every module's classes
    'a=""; for d in $(find . -path "*/{classes}" -type d); do a="$a --classfiles $d"; done; '
    'for d in $(find . -path "*/src/main/java" -type d); do a="$a --sourcefiles $d"; done; '
    "[ -f {out}/jacoco.exec ] && java -jar {out}/jacoco/cli.jar report {out}/jacoco.exec $a "
    "--xml {out}/jacoco.xml > /dev/null 2>&1"
)
