FROM eclipse-temurin:21-jdk AS build
WORKDIR /app
COPY .mvn .mvn
COPY mvnw pom.xml ./
RUN chmod +x mvnw && ./mvnw -q -B dependency:go-offline
COPY src src
RUN ./mvnw -q -B package -DskipTests

# the Playwright image ships Java, Chromium and its system libraries
FROM mcr.microsoft.com/playwright/java:v1.55.0-noble
WORKDIR /app
COPY --from=build /app/target/backend-*.jar app.jar
ENV PLAYWRIGHT_SKIP_BROWSER_DOWNLOAD=1
USER pwuser
EXPOSE 8080
ENTRYPOINT ["java", "-XX:MaxRAMPercentage=75", "-jar", "app.jar"]
