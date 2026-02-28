FROM eclipse-temurin:21-jre
WORKDIR /app
COPY target/backend.jar /app/backend.jar
EXPOSE 8080
ENTRYPOINT ["java","-jar","/app/backend.jar"]
