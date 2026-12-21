# ============================================================
# Backend: Spring Boot (Java + Maven Wrapper)
# ขั้นที่ 1 build jar ด้วย ./mvnw → ขั้นที่ 2 รันด้วย JRE อย่างเดียว
# ============================================================
# [แก้] เลข 17 ให้ตรงกับ <java.version> ใน pom.xml (17, 21 หรือ 25) ทั้ง 2 บรรทัด FROM
FROM eclipse-temurin:17-jdk AS build
WORKDIR /app

# 1) ดาวน์โหลด Maven และ dependency ก่อน (แยก layer → แก้โค้ดแล้ว build ใหม่ไม่ต้องโหลดซ้ำ)
#    ใช้ ./mvnw ที่ Spring Initializr สร้างให้ จะได้ Maven เวอร์ชันเดียวกับในเครื่อง
COPY mvnw pom.xml ./
COPY .mvn .mvn
# sed ลบ \r ที่ติดมาจาก Windows (ไม่งั้นขึ้น ./mvnw: not found)
RUN sed -i 's/\r$//' mvnw && chmod +x mvnw && ./mvnw -B -q dependency:go-offline

# 2) build jar (ข้าม test เพื่อให้ build เร็ว ควรรัน test ใน CI แยก)
COPY src ./src
RUN ./mvnw -B -q package -DskipTests

# ------------------------------------------------------------
# ใช้ -jre (Ubuntu) ไม่ใช้ -jre-alpine เพราะ alpine ของ Java 17 ไม่มี image สำหรับ ARM (Mac M1/M2/M3)
FROM eclipse-temurin:17-jre
WORKDIR /app
# pom.xml ตั้ง <finalName>app</finalName> ไว้ จึงได้ target/app.jar เสมอ
COPY --from=build /app/target/app.jar app.jar
ENV PORT=8080
# ไม่รันเป็น root
RUN useradd --system --create-home spring
USER spring
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "/app/app.jar"]
