FROM maven:3.9-eclipse-temurin-21 AS build
WORKDIR /app
COPY pom.xml maven-mirror.xml ./
RUN mvn -q -B -s maven-mirror.xml dependency:go-offline
COPY src src
RUN mvn -q -B -s maven-mirror.xml package -DskipTests

# the Playwright image ships Java, Chromium and its system libraries
FROM mcr.microsoft.com/playwright/java:v1.55.0-noble
WORKDIR /app
COPY --from=build /app/target/backend-*.jar app.jar
ENV PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1
USER pwuser
EXPOSE 8080
ENTRYPOINT ["java", "-XX:MaxRAMPercentage=75", "-jar", "app.jar"]
