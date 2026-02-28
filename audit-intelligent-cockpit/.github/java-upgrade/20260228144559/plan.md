# Upgrade Plan: audit-intelligent-cockpit (20260228144559)

- **Generated**: 2026-02-28 14:45:59
- **HEAD Branch**: main
- **HEAD Commit ID**: ab60fce50164f9ff3fd935c69a841d9fb5684904

## Available Tools

**JDKs**
- JDK 17: C:\Users\Holmes\.jdks\ms-17.0.17\bin (current project JDK, used by Step 2)
- JDK 21: C:\Program Files\Eclipse Adoptium\jdk-21.0.6.7-hotspot\bin (target JDK, used by Step 4)

**Build Tools**
- Maven 3.9.12: D:\Project\ENV\Maven\bin

## Guidelines

> Note: You can add any specific guidelines or constraints for the upgrade process here if needed, bullet points are preferred. <!-- this note is for users, NEVER remove it -->

## Options

- Working branch: appmod/java-upgrade-20260228144559 <!-- user specified, NEVER remove it -->
- Run tests before and after the upgrade: true <!-- user specified, NEVER remove it -->

## Upgrade Goals

- Upgrade Java from 17 to 21

## Technology Stack

| Technology/Dependency | Current | Min Compatible | Why Incompatible |
| --------------------- | ------- | -------------- | ---------------- |
| Java                  | 17      | 21             | User requested   |
| Spring Boot           | 3.5.0   | 3.5.0          | -                |
| Spring Framework      | 6.2.x   | 6.2.x          | -                |
| MySQL Connector J     | 8.4.0   | 8.4.0          | -                |
| MyBatis Plus          | 3.5.7   | 3.5.7          | -                |
| MyBatis Spring        | 3.0.3   | 3.0.3          | -                |
| JJWT                  | 0.12.5  | 0.12.5         | -                |
| Lombok                | (managed) | (managed)    | -                |
| Tomcat                | 10.1.50 | 10.1.50        | -                |

### Derived Upgrades

No derived upgrades required. Spring Boot 3.5.0 and all project dependencies are already compatible with Java 21.

## Upgrade Steps

- **Step 1: Setup Environment**
  - **Rationale**: Verify all required JDKs and build tools are available for the upgrade process.
  - **Changes to Make**:
    - [ ] Verify JDK 17 availability using `#list_jdks`
    - [ ] Verify JDK 21 availability using `#list_jdks`
    - [ ] Verify Maven 3.9.12 availability
  - **Verification**:
    - Command: `#list_jdks` to confirm JDK availability
    - Expected: JDK 17 and JDK 21 available at specified paths

---

- **Step 2: Setup Baseline**
  - **Rationale**: Establish pre-upgrade compile and test results with JDK 17 to measure upgrade success against.
  - **Changes to Make**:
    - [ ] Run baseline compilation with JDK 17
    - [ ] Run baseline tests with JDK 17
  - **Verification**:
    - Command: `mvn clean compile test-compile -q && mvn clean test -q`
    - JDK: C:\Users\Holmes\.jdks\ms-17.0.17\bin
    - Expected: Document compilation and test results (forms acceptance criteria)

---

- **Step 3: Update Java Version to 21**
  - **Rationale**: Update the Java version property in backend/pom.xml to target Java 21. This is the primary upgrade action since all dependencies are already Java 21 compatible.
  - **Changes to Make**:
    - [ ] Update `<java.version>17</java.version>` to `<java.version>21</java.version>` in backend/pom.xml
    - [ ] Verify no other Java version references need updating
  - **Verification**:
    - Command: `mvn clean compile test-compile -q`
    - JDK: C:\Program Files\Eclipse Adoptium\jdk-21.0.6.7-hotspot\bin
    - Expected: Compilation SUCCESS (tests may fail - will be fixed in Final Validation)

---

- **Step 4: Final Validation**
  - **Rationale**: Verify all upgrade goals met, project compiles successfully with JDK 21, and all tests pass.
  - **Changes to Make**:
    - [ ] Verify java.version is set to 21 in backend/pom.xml
    - [ ] Clean rebuild with JDK 21
    - [ ] Fix any remaining compilation errors
    - [ ] Run full test suite and fix ALL test failures (iterative fix loop until 100% pass)
    - [ ] Verify all modules in multi-module project compile and test successfully
  - **Verification**:
    - Command: `mvn clean test -q`
    - JDK: C:\Program Files\Eclipse Adoptium\jdk-21.0.6.7-hotspot\bin
    - Expected: Compilation SUCCESS + 100% tests pass

## Key Challenges

- **Multi-Module Project Compilation**
  - **Challenge**: This is a multi-module project (backend, data-service, message-center). All modules must compile successfully with Java 21.
  - **Strategy**: Update Java version in backend/pom.xml. Verify compilation for all modules. Address any module-specific compilation errors if they arise.

- **Java 21 API Compatibility**
  - **Challenge**: Ensure no usage of APIs deprecated or removed in Java 21, and verify compatibility with any Java 21-specific behaviors.
  - **Strategy**: Run full compilation and test suite with JDK 21. Address any deprecation warnings or runtime issues. Since Spring Boot 3.5.0 and all dependencies are already Java 21 compatible, risk is minimal.
