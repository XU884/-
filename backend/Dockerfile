# 后端镜像：Maven 多阶段构建（构建阶段使用国内镜像加速）
FROM maven:3.9.9-eclipse-temurin-21 AS build
WORKDIR /app
# 阿里云 Maven 镜像（国内网络加速）
COPY maven-settings.xml /root/.m2/settings.xml
COPY pom.xml .
RUN mvn -B dependency:go-offline
COPY src ./src
RUN mvn -B package -DskipTests

FROM eclipse-temurin:21-jre
WORKDIR /app
ENV TZ=Asia/Shanghai
COPY --from=build /app/target/*.jar app.jar
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "app.jar"]
