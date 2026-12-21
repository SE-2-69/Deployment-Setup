# ============================================================
# Backend: Spring Boot (Java + Maven Wrapper)
# ขั้นที่ 1 build jar ด้วย ./mvnw → ขั้นที่ 2 รันด้วย JRE อย่างเดียว
# รูปแบบ: multi-stage build (2 ขั้น) ดูหัวข้อ [STAGE 1/2] และ [STAGE 2/2] ด้านล่าง
# ============================================================

# ============================================================
# [STAGE 1/2] ขั้นที่ 1: BUILD   (ตั้งชื่อขั้นนี้ว่า "build" ด้วย AS build)
# มีของครบสำหรับ build: JDK (มี compiler) + Maven + source code
# งานของขั้นนี้: compile และแพ็กเป็นไฟล์ app.jar
# ทุกอย่างในขั้นนี้จะถูกทิ้ง ไม่อยู่ใน image สุดท้าย
# ============================================================
# [แก้] เลข 17 ให้ตรงกับ <java.version> ใน pom.xml (17, 21 หรือ 25) ทั้ง 2 บรรทัด FROM
FROM eclipse-temurin:17-jdk AS build
WORKDIR /app

# 1.1) ดาวน์โหลด Maven และ dependency ก่อน (แยก layer → แก้โค้ดแล้ว build ใหม่ไม่ต้องโหลดซ้ำ)
#      ใช้ ./mvnw ที่ Spring Initializr สร้างให้ จะได้ Maven เวอร์ชันเดียวกับในเครื่อง
COPY mvnw pom.xml ./
COPY .mvn .mvn
# sed ลบ \r ที่ติดมาจาก Windows (ไม่งั้นขึ้น ./mvnw: not found)
RUN sed -i 's/\r$//' mvnw && chmod +x mvnw && ./mvnw -B -q dependency:go-offline

# 1.2) build jar (ข้าม test เพื่อให้ build เร็ว ควรรัน test ใน CI แยก)
COPY src ./src
RUN ./mvnw -B -q package -DskipTests

# ============================================================
# [STAGE 2/2] ขั้นที่ 2: RUN   (image สุดท้าย ที่จะ push และรันบน server)
# เริ่มจาก image ใหม่ที่สะอาด ของจากขั้นที่ 1 ไม่ติดมาเอง
# ต้องหยิบมาเองทีละอย่างด้วย COPY --from=build
# ใน image นี้มีแค่: JRE (รันได้อย่างเดียว) + ไฟล์ app.jar
# (ไม่มี JDK, ไม่มี Maven, ไม่มี source code)
# ============================================================
# ใช้ -jre (Ubuntu) ไม่ใช้ -jre-alpine เพราะ alpine ของ Java 17 ไม่มี image สำหรับ ARM (Mac M1/M2/M3)
FROM eclipse-temurin:17-jre
WORKDIR /app
# pom.xml ตั้ง <finalName>app</finalName> ไว้ จึงได้ target/app.jar เสมอ
# COPY --from=build = หยิบไฟล์ที่ได้จากขั้นที่ 1 มาใส่ขั้นที่ 2
COPY --from=build /app/target/app.jar app.jar
ENV PORT=8080
# ไม่รันเป็น root
RUN useradd --system --create-home spring
USER spring
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "/app/app.jar"]
