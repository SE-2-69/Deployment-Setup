"""Guide: moving a project's database to PostgreSQL."""
from common import *
from dbvariants import DB, SHARED_TABLE, SUPABASE_NOTE

DB_RUN = '''docker run -d --name dev-postgres -p 5432:5432 \\
  -e POSTGRES_USER=app -e POSTGRES_PASSWORD=change-me -e POSTGRES_DB=app_db \\
  postgres:17-alpine
docker ps          # ต้องเห็น dev-postgres สถานะ Up'''


def build():
    body = f"""
<div class="kicker">Deployment Setup: คู่มือเสริม</div>
<h1>ฐานข้อมูลใน Docker</h1>
<div class="sub">ค่าตั้งค่าของ PostgreSQL, MySQL, MongoDB, Supabase และ SQLite สำหรับ backend ที่รันใน container และวิธีย้ายมา PostgreSQL (ถ้าต้องการ)</div>
{note('ใช้ฐานข้อมูลเดิมของโปรเจกต์ได้เลย <b>ไม่ต้องย้าย</b> ส่วนที่ 1 สรุปค่าตั้งค่าของแต่ละฐานข้อมูล ส่วนโค้ดเชื่อมต่อของแต่ละ stack อยู่ใน<b>ภาคผนวก ก</b> ของเอกสาร backend ส่วนที่ 2 (การย้ายมา PostgreSQL) มีไว้สำหรับทีมที่อยากย้ายเองเท่านั้น', 'ok', 'อ่านก่อน')}
<ul class="toc"><li>ส่วนที่ 1: ค่าตั้งค่าของแต่ละฐานข้อมูล</li><li>1.1 สรุปค่าตั้งค่า</li><li>1.2 เปิดฐานข้อมูลในเครื่อง</li><li>1.3 connection string ของแต่ละภาษา</li><li>1.4 Supabase</li><li>1.5 SQLite</li><li>1.6 backup ข้อมูลบน server</li><li>ส่วนที่ 2: ย้ายมา PostgreSQL (ไม่บังคับ)</li></ul>

<h2 class="pb">ส่วนที่ 1: ค่าตั้งค่าของแต่ละฐานข้อมูล</h2>
<p>หลักเดียวกันทุกฐานข้อมูล: ฐานข้อมูลเป็นอีก container หนึ่ง (ใช้ image ทางการ ไม่ต้อง build เอง) backend เรียกด้วย<b>ชื่อ service</b> ใน compose ค่าเชื่อมต่อทั้งหมดส่งผ่าน env และข้อมูลเก็บใน <b>volume</b> เพื่อไม่ให้หายเมื่อสร้าง container ใหม่</p>
<h3>1.1 สรุปค่าตั้งค่า</h3>
{SHARED_TABLE}
<h3>1.2 เปิดฐานข้อมูลในเครื่อง (ตอน dev)</h3>
{code(DB['postgres']['dev'], 'bash', 'PostgreSQL')}
{code(DB['mysql']['dev'], 'bash', 'MySQL')}
{code(DB['mongo']['dev'], 'bash', 'MongoDB (ตอน dev ไม่ตั้งรหัสผ่านได้)')}
{ul(['ตรวจว่าเปิดอยู่: ' + c('docker ps') + ' (ปิด: ' + c('docker stop <ชื่อ>') + ' เปิดอีกครั้ง: ' + c('docker start <ชื่อ>') + ')',
     'ถ้าขึ้น ' + c('port is already allocated') + ' แปลว่าเครื่องติดตั้งฐานข้อมูลนั้นไว้แล้ว เปลี่ยน port ฝั่งซ้าย เช่น ' + c('-p 3307:3306') + ' แล้วใช้ port นั้นใน URL',
     'ดูข้อมูล: PostgreSQL ใช้ pgAdmin / DBeaver, MySQL ใช้ MySQL Workbench / DBeaver, MongoDB ใช้ MongoDB Compass (URL ' + c('mongodb://localhost:27017') + ')'])}
<h3>1.3 connection string ของแต่ละภาษา / library</h3>
{table(['library', 'PostgreSQL', 'MySQL', 'MongoDB'], [
    ['Node: pg, TypeORM, Prisma, Drizzle, Sequelize', c('postgresql://u:p@postgres:5432/db'), c('mysql://u:p@mysql:3306/db'), '–'],
    ['Node: Mongoose, Prisma (Mongo)', '–', '–', c('mongodb://u:p@mongo:27017/db?authSource=admin')],
    ['Go: GORM / pgx', c('postgresql://...') + ' หรือ ' + c('host=postgres user=u password=p dbname=db port=5432 sslmode=disable'), c('u:p@tcp(mysql:3306)/db?parseTime=True'), 'mongo-driver: ' + c('mongodb://...')],
    ['Java: Spring (JDBC)', c('jdbc:postgresql://postgres:5432/db') + ' + user/password แยก', c('jdbc:mysql://mysql:3306/db') + ' + user/password แยก', c('spring.mongodb.uri') + ' (Boot 4) / ' + c('spring.data.mongodb.uri') + ' (Boot 3)'],
], ['24%', '26%', '25%', '25%'])}
{note('host ใน URL: ตอน dev ใช้ ' + c('localhost') + ' ใน compose ใช้ชื่อ service (' + c('postgres') + ', ' + c('mysql') + ', ' + c('mongo') + ') ถ้ารหัสผ่านมีอักขระพิเศษ เช่น ' + c('@ : / #') + ' ต้อง URL-encode หรือเลือกรหัสที่มีแค่ตัวอักษรและตัวเลข (' + c('openssl rand -hex 24') + ')', 'warn')}
<h3>1.4 Supabase (PostgreSQL บน cloud)</h3>
{SUPABASE_NOTE}
{note('Node (pg, TypeORM, Drizzle, Prisma 7 adapter) ต้องเปิด SSL ในโค้ดด้วย ' + c('ssl: { rejectUnauthorized: false }') + ' (ตัวอย่างในภาคผนวก ก ใช้ env ' + c('DB_SSL=true') + ') ส่วน Go, Java และ Prisma 5–6 ใส่ ' + c('?sslmode=require') + ' ท้าย URL ก็พอ')}
<h3>1.5 SQLite</h3>
{ul(['SQLite เป็นไฟล์เดียวอยู่ใน container ของ backend ไม่มี service ฐานข้อมูลแยก',
     'ไฟล์ต้องอยู่ใน <b>volume</b> (เช่น ' + c('/data/app.db') + ') ไม่งั้นข้อมูลหายทุกครั้งที่ update image',
     'user ที่รันโปรแกรมใน container ต้องเขียนโฟลเดอร์นั้นได้ (ดูตัวอย่าง Go ในภาคผนวก ก ของเอกสาร Go)',
     'รัน backend ได้ทีละ 1 container เท่านั้น เหมาะกับข้อมูลน้อย ถ้ามีผู้ใช้พร้อมกันมากควรใช้ PostgreSQL / MySQL'])}
<h3>1.6 backup ข้อมูลบน server</h3>
{code("""# PostgreSQL
docker compose exec -T postgres pg_dump -U app app_db > backup.sql
# MySQL
docker compose exec -T mysql sh -c 'mysqldump -u app -p"$MYSQL_PASSWORD" app_db' > backup.sql
# MongoDB (มีรหัสผ่าน)
docker compose exec -T mongo sh -c 'mongodump --archive -u app -p "$MONGO_INITDB_ROOT_PASSWORD" --authenticationDatabase admin' > backup.archive""", 'bash')}
{note('ห้ามเปิด port ของฐานข้อมูลออกอินเทอร์เน็ตบน server (ไม่ต้องใส่ ' + c('ports:') + ' ให้ service ฐานข้อมูล) backend เรียกผ่าน network ภายในของ compose ได้อยู่แล้ว', 'warn')}

<h2 class="pb">ส่วนที่ 2: ย้ายมา PostgreSQL (ไม่บังคับ)</h2>
<p>ใช้เมื่อทีมตัดสินใจเองว่าอยากเปลี่ยนมาใช้ PostgreSQL เท่านั้น ถ้าไม่ย้าย ข้ามส่วนนี้ได้ทั้งหมด</p>
<h3>เลือกหัวข้อที่ตรงกับโปรเจกต์</h3>
{table(['ตอนนี้ใช้', 'Backend', 'หัวข้อ', 'ขนาดงาน'], [
    ['MySQL / MariaDB', 'Express (mysql2) หรือ ORM ใด ๆ', 'A', 'เล็ก–กลาง: เปลี่ยน driver และแก้ SQL บางจุด'],
    ['MongoDB (Mongoose)', 'NestJS', 'B', 'ใหญ่: เปลี่ยน model เป็น entity และแก้ query ทุกจุด'],
    ['MongoDB (Spring Data MongoDB)', 'Spring Boot', 'C', 'กลาง–ใหญ่: เปลี่ยน @Document เป็น @Entity และ repository'],
    ['SQLite', 'Go (GORM) หรืออื่น ๆ', 'D', 'เล็ก: เปลี่ยน driver'],
    ['Supabase', 'ทุกแบบ', 'E', 'เล็ก: เปลี่ยน connection string และเลิกพึ่งฟีเจอร์เฉพาะของ Supabase'],
], ['26%', '26%', '13%', '35%'])}
{note('ทำบน branch ใหม่ (' + c('git checkout -b move-to-postgres') + ') ย้ายให้เสร็จและทดสอบทุก API ในเครื่องผ่านก่อน แล้วค่อยทำเอกสาร Docker ของ backend ต่อ', 'warn', 'ลำดับการทำ')}

<h3>2.1 สิ่งที่เปลี่ยนเมื่อย้ายฐานข้อมูล</h3>
<p>ไม่ว่าย้ายจากอะไร งานแบ่งเป็น 5 ส่วนเหมือนกัน ทำทีละส่วนแล้วทดสอบ</p>
{flow('1. เปิด PostgreSQL ในเครื่อง', '2. เปลี่ยน driver / library', '3. เปลี่ยน connection เป็น DATABASE_URL', '4. แปลง schema / model', '5. แก้ query แล้วทดสอบทุก API')}
{table(['ส่วน', 'ต้องทำอะไร'], [
    ['driver / library', 'ถอด package ของฐานข้อมูลเดิม ติดตั้งของ PostgreSQL (' + c('pg') + ', ' + c('@nestjs/typeorm') + ', ' + c('org.postgresql:postgresql') + ', ' + c('gorm.io/driver/postgres') + ')'],
    ['connection', 'ใช้ URL เดียว: ' + c('postgresql://<user>:<รหัส>@<host>:5432/<ชื่อ db>') + ' อ่านจาก env ' + c('DATABASE_URL')],
    ['schema / model', 'กำหนดตารางและชนิดข้อมูลให้ชัด (PostgreSQL เข้มเรื่องชนิดข้อมูลกว่า MySQL และ MongoDB มาก)'],
    ['query', 'แก้ SQL ที่ใช้ไวยากรณ์เฉพาะของฐานข้อมูลเดิม หรือ query แบบ MongoDB'],
    ['frontend', 'ถ้า id เปลี่ยนจาก ' + c('_id') + ' (string) เป็น ' + c('id') + ' (ตัวเลข) ต้องแก้ frontend ทุกจุดที่อ้างถึง'],
], ['20%', '80%'])}

<h3>2.2 เปิด PostgreSQL ในเครื่อง</h3>
{code(DB_RUN, 'bash')}
<p>URL สำหรับเชื่อมต่อในเครื่อง: {c('postgresql://app:change-me@localhost:5432/app_db')} ดูข้อมูลด้วย pgAdmin หรือ DBeaver (เลือกชนิด PostgreSQL, host {c('localhost')}, port {c('5432')}, user {c('app')}, password {c('change-me')}, database {c('app_db')})</p>
{note('ถ้าขึ้น ' + c('port is already allocated') + ' แปลว่าเครื่องมี PostgreSQL ติดตั้งอยู่แล้ว ใช้ ' + c('-p 5433:5432') + ' แล้วเปลี่ยน URL เป็น ' + c('localhost:5433'))}

<h3>2.3 เทียบชนิดข้อมูล</h3>
{table(['ข้อมูล', 'MySQL', 'MongoDB / SQLite', 'PostgreSQL'], [
    ['id เลขรัน', c('INT AUTO_INCREMENT'), c('ObjectId') + ' / ' + c('INTEGER PRIMARY KEY'), c('SERIAL') + ' หรือ ' + c('INT GENERATED ALWAYS AS IDENTITY')],
    ['ข้อความ', c('VARCHAR(n)') + ', ' + c('TEXT'), c('String') + ' / ' + c('TEXT'), c('VARCHAR(n)') + ', ' + c('TEXT')],
    ['จริง/เท็จ', c('TINYINT(1)') + ', ' + c('BOOLEAN'), c('Boolean') + ' / ' + c('INTEGER 0,1'), c('BOOLEAN') + ' (ค่า true/false เท่านั้น)'],
    ['วันเวลา', c('DATETIME') + ', ' + c('TIMESTAMP'), c('Date') + ' / ' + c('TEXT'), c('TIMESTAMPTZ') + ' (แนะนำ) หรือ ' + c('TIMESTAMP')],
    ['เงิน / ทศนิยม', c('DECIMAL(10,2)'), c('Number') + ' / ' + c('REAL'), c('NUMERIC(10,2)')],
    ['ตัวเลือก', c("ENUM('a','b')"), c('String'), c('TEXT') + ' + ' + c('CHECK') + ' หรือ ' + c('CREATE TYPE ... AS ENUM')],
    ['JSON / ข้อมูลซ้อน', c('JSON'), 'object / array ใน document', c('JSONB')],
    ['list ของค่า', '–', c('[String]'), c('TEXT[]') + ' หรือแยกตาราง'],
], ['18%', '24%', '27%', '31%'])}

<h2 class="pb">A. MySQL → PostgreSQL</h2>
<h3>A.1 ถ้าใช้ ORM (Sequelize, TypeORM, Prisma, Knex)</h3>
{table(['ORM', 'ต้องเปลี่ยน'], [
    ['Sequelize', c('npm uninstall mysql2 && npm install pg pg-hstore') + ' แล้ว ' + c("new Sequelize(process.env.DATABASE_URL, { dialect: 'postgres' })")],
    ['TypeORM', c('npm uninstall mysql2 && npm install pg') + ' แล้วเปลี่ยน ' + c("type: 'mysql'") + ' เป็น ' + c("type: 'postgres'") + ' และใช้ ' + c('url: process.env.DATABASE_URL')],
    ['Prisma', 'ใน schema.prisma เปลี่ยน ' + c('provider = "mysql"') + ' เป็น ' + c('"postgresql"') + ' ลบโฟลเดอร์ prisma/migrations เดิม แล้ว ' + c('npx prisma migrate dev --name init') + ' ใหม่ (Prisma 7 ต้องเปลี่ยน adapter เป็น ' + c('@prisma/adapter-pg') + ' ด้วย)'],
    ['Knex', 'เปลี่ยน ' + c("client: 'mysql2'") + ' เป็น ' + c("client: 'pg'") + ' และ ' + c('connection: process.env.DATABASE_URL')],
], ['16%', '84%'])}
<p>จากนั้นตรวจ raw SQL ที่เขียนเอง (ถ้ามี) ตามตารางหัวข้อ A.3</p>

<h3>A.2 ถ้าใช้ mysql2 เขียน SQL เอง (Express)</h3>
{code('npm uninstall mysql2\nnpm install pg', 'bash')}
{ba('''import mysql from "mysql2/promise";
export const pool = mysql.createPool({
  host: "localhost", user: "root",
  password: "1234", database: "app_db",
});''', '''import pg from "pg";
export const pool = new pg.Pool({
  connectionString: process.env.DATABASE_URL,
});''', 'javascript', 'เดิม (db.js)', 'แก้เป็น')}
{ba('''// ผลลัพธ์เป็น [rows, fields]
const [rows] = await pool.query(
  "SELECT * FROM users WHERE email = ?",
  [email]);

const [r] = await pool.query(
  "INSERT INTO users (name) VALUES (?)", [name]);
const id = r.insertId;''', '''// ผลลัพธ์เป็น object ที่มี rows
const { rows } = await pool.query(
  "SELECT * FROM users WHERE email = $1",
  [email]);

const { rows: [u] } = await pool.query(
  "INSERT INTO users (name) VALUES ($1) RETURNING id", [name]);
const id = u.id;''', 'javascript', 'เดิม (query)', 'แก้เป็น')}
{ul(['ทุกจุดที่ใช้ ' + c('?') + ' ต้องเปลี่ยนเป็น ' + c('$1, $2, $3') + ' ตามลำดับ',
     c('const [rows] = await ...') + ' เปลี่ยนเป็น ' + c('const { rows } = await ...') + ' (ไม่งั้น rows จะเป็น undefined)',
     c('result.insertId') + ' ไม่มีใน pg ใช้ ' + c('RETURNING id') + ' แทน ส่วน ' + c('affectedRows') + ' เปลี่ยนเป็น ' + c('rowCount'),
     'transaction: ' + c('const client = await pool.connect()') + ' แล้ว ' + c("client.query('BEGIN')") + ' / ' + c("'COMMIT'") + ' / ' + c("'ROLLBACK'") + ' และ ' + c('client.release()')])}

<h3>A.3 ไวยากรณ์ SQL ที่ต่างกัน</h3>
{table(['MySQL', 'PostgreSQL', 'หมายเหตุ'], [
    [c('`table`'), c('"table"') + ' หรือไม่ต้องครอบ', 'ชื่อที่ไม่ครอบด้วย " จะถูกแปลงเป็นตัวเล็กเสมอ ใช้ชื่อตัวเล็ก + _ ปลอดภัยที่สุด'],
    [c('INT AUTO_INCREMENT PRIMARY KEY'), c('SERIAL PRIMARY KEY'), ''],
    [c("'a' + 'b'") + ' / ' + c('CONCAT()'), c("'a' || 'b'") + ' / ' + c('CONCAT()'), ''],
    [c('LIMIT 10, 20'), c('LIMIT 20 OFFSET 10'), ''],
    [c('IFNULL(x, 0)'), c('COALESCE(x, 0)'), ''],
    [c("LIKE 'abc%'") + ' (ไม่สนตัวพิมพ์)', c("ILIKE 'abc%'"), 'LIKE ของ PostgreSQL สนตัวพิมพ์เล็ก-ใหญ่'],
    [c('INSERT ... ON DUPLICATE KEY UPDATE'), c('INSERT ... ON CONFLICT (col) DO UPDATE SET ...'), 'col ต้องมี UNIQUE'],
    [c('GROUP_CONCAT(x)'), c("string_agg(x, ',')"), ''],
    [c('NOW()') + ', ' + c('CURDATE()'), c('NOW()') + ', ' + c('CURRENT_DATE'), ''],
    [c('DATE_FORMAT(d, ...)'), c("to_char(d, 'YYYY-MM-DD')"), ''],
    ['เปรียบเทียบ boolean กับ 1/0', c('WHERE active = true'), 'PostgreSQL ไม่ยอมให้เทียบ boolean กับตัวเลข'],
    [c('ENGINE=InnoDB') + ', ' + c('CHARSET=utf8mb4'), 'ลบทิ้ง', 'PostgreSQL เป็น UTF-8 อยู่แล้ว'],
], ['33%', '37%', '30%'])}

<h2 class="pb">B. NestJS + Mongoose (MongoDB) → TypeORM + PostgreSQL</h2>
<p>MongoDB เก็บข้อมูลเป็น document ที่ไม่มีโครงสร้างตายตัว PostgreSQL เก็บเป็นตารางที่ต้องกำหนดคอลัมน์ให้ชัด งานหลักคือเปลี่ยน <b>Schema → Entity</b> และ <b>Model → Repository</b> ทีละ module</p>
<h3>B.1 ติดตั้ง package</h3>
{code('''npm uninstall @nestjs/mongoose mongoose
npm install @nestjs/typeorm typeorm pg''', 'bash')}
<h3>B.2 app.module.ts</h3>
{ba('''MongooseModule.forRoot(
  "mongodb://localhost:27017/app_db"
),''', '''TypeOrmModule.forRoot({
  type: "postgres",
  url: process.env.DATABASE_URL,
  autoLoadEntities: true,
  synchronize: process.env.DB_SYNC !== "false",
}),''', 'typescript')}
<h3>B.3 Schema → Entity</h3>
{ba('''@Schema({ timestamps: true })
export class Product {
  @Prop({ required: true })
  name: string;

  @Prop()
  price: number;

  @Prop([String])
  tags: string[];

  @Prop({ type: Types.ObjectId, ref: "User" })
  owner: User;
}
export const ProductSchema =
  SchemaFactory.createForClass(Product);''', '''@Entity("products")
export class Product {
  @PrimaryGeneratedColumn()
  id: number;

  @Column()
  name: string;

  @Column("numeric", { precision: 10, scale: 2, nullable: true })
  price: string;            // numeric คืนค่าเป็น string

  @Column("text", { array: true, default: () => "'{}'" })
  tags: string[];

  @ManyToOne(() => User, (u) => u.products)
  owner: User;

  @CreateDateColumn() createdAt: Date;
  @UpdateDateColumn() updatedAt: Date;
}''', 'typescript', 'เดิม (product.schema.ts)', 'แก้เป็น (product.entity.ts)')}
{table(['Mongoose', 'TypeORM'], [
    [c('_id') + ' (ObjectId)', c('@PrimaryGeneratedColumn() id: number') + ' หรือ ' + c("@PrimaryGeneratedColumn('uuid') id: string") + ' ถ้าอยากให้ id ยังเป็น string'],
    [c('@Prop({ required: true })'), c('@Column()') + ' (ไม่ใส่ nullable = ห้ามว่าง)'],
    [c('@Prop()') + ' ที่ไม่บังคับ', c('@Column({ nullable: true })')],
    [c('@Prop({ unique: true })'), c('@Column({ unique: true })')],
    [c('@Prop({ enum: [...] })'), c("@Column({ type: 'enum', enum: Role })")],
    [c('timestamps: true'), c('@CreateDateColumn()') + ' และ ' + c('@UpdateDateColumn()')],
    ['ref ไปอีก collection', c('@ManyToOne') + ' / ' + c('@OneToMany') + ' (และ ' + c('@JoinTable') + ' ถ้าเป็น many-to-many)'],
    ['object ซ้อน (sub-document)', 'แยกเป็น entity ใหม่ + ' + c('@OneToMany') + ' หรือเก็บเป็น ' + c("@Column('jsonb')") + ' ถ้าไม่ต้อง query ข้างใน'],
    [c('[String]'), c("@Column('text', { array: true })") + ' หรือ ' + c("@Column('jsonb')")],
], ['35%', '65%'])}
<h3>B.4 Module และ Service</h3>
{ba('''// products.module.ts
MongooseModule.forFeature([
  { name: Product.name, schema: ProductSchema },
]),

// products.service.ts
constructor(
  @InjectModel(Product.name)
  private model: Model<Product>,
) {}''', '''// products.module.ts
TypeOrmModule.forFeature([Product]),


// products.service.ts
constructor(
  @InjectRepository(Product)
  private repo: Repository<Product>,
) {}''', 'typescript')}
{table(['Mongoose', 'TypeORM (repo = Repository&lt;Product&gt;)'], [
    [c('model.find()'), c('repo.find()')],
    [c('model.find({ owner: id })'), c('repo.find({ where: { owner: { id } } })')],
    [c('model.findById(id)'), c('repo.findOneBy({ id })')],
    [c('model.findOne({ email })'), c('repo.findOneBy({ email })')],
    [c('model.create(dto)') + ' / ' + c('new model(dto).save()'), c('repo.save(repo.create(dto))')],
    [c('model.findByIdAndUpdate(id, dto, { new: true })'), c('await repo.update(id, dto); return repo.findOneBy({ id })')],
    [c('model.findByIdAndDelete(id)') + ' / ' + c('deleteOne'), c('repo.delete(id)')],
    [c('.populate("owner")'), c("repo.find({ relations: { owner: true } })")],
    [c('.sort({ createdAt: -1 }).limit(10).skip(20)'), c("repo.find({ order: { createdAt: 'DESC' }, take: 10, skip: 20 })")],
    [c('{ price: { $gte: 100 } }'), c('{ price: MoreThanOrEqual(100) }') + ' (import จาก typeorm)'],
    [c('{ _id: { $in: ids } }'), c('{ id: In(ids) }')],
    [c('{ name: /abc/i }') + ' / ' + c('$regex'), c("{ name: ILike('%abc%') }")],
    [c('model.countDocuments(filter)'), c('repo.count({ where: filter })')],
    [c('aggregate([...])'), c("repo.createQueryBuilder('p')...") + ' หรือ ' + c('repo.query(sql)')],
], ['48%', '52%'])}
{ul(['id ที่รับจาก URL เป็น string ใช้ ' + c('ParseIntPipe') + ' แปลงเป็นตัวเลข: ' + c("@Param('id', ParseIntPipe) id: number"),
     'ตรวจ DTO / class-validator: ' + c('@IsMongoId()') + ' เปลี่ยนเป็น ' + c('@IsInt()') + ' หรือ ' + c('@IsUUID()'),
     'frontend: แก้ทุกจุดที่ใช้ ' + c('item._id') + ' เป็น ' + c('item.id') + ' (ค้นด้วย ' + c('grep -rn "_id" src/') + ')'])}

<h2 class="pb">C. Spring Boot + MongoDB → Spring Data JPA + PostgreSQL</h2>
<p>ตัวอย่างใน {c('Deployment-Setup/after setup/backend/spring-boot')} เป็น JPA + PostgreSQL แล้ว ใช้เทียบได้ทุกไฟล์</p>
<h3>C.1 pom.xml</h3>
{ba('''<dependency>
  <groupId>org.springframework.boot</groupId>
  <artifactId>spring-boot-starter-data-mongodb</artifactId>
</dependency>''', '''<dependency>
  <groupId>org.springframework.boot</groupId>
  <artifactId>spring-boot-starter-data-jpa</artifactId>
</dependency>
<dependency>
  <groupId>org.postgresql</groupId>
  <artifactId>postgresql</artifactId>
  <scope>runtime</scope>
</dependency>''', 'xml')}
<p>Spring Boot 4 มี test starter แยก: เปลี่ยน {c('spring-boot-starter-data-mongodb-test')} เป็น {c('spring-boot-starter-data-jpa-test')} ด้วย (Spring Boot 3 ไม่มี ไม่ต้องทำ)</p>
<h3>C.2 application.properties</h3>
{ba('''spring.data.mongodb.uri=mongodb://localhost:27017/app_db
# Boot 4: spring.mongodb.uri=...''', '''spring.datasource.url=${DB_URL:jdbc:postgresql://localhost:5432/app_db}
spring.datasource.username=${DB_USER:app}
spring.datasource.password=${DB_PASSWORD:change-me}
spring.jpa.hibernate.ddl-auto=${DDL_AUTO:update}
spring.jpa.open-in-view=false''', 'properties')}
<h3>C.3 Document → Entity และ Repository</h3>
{ba('''@Document("products")
public class Product {
  @Id
  private String id;
  private String name;
  private List<String> tags;
  @DBRef
  private User owner;
}

public interface ProductRepository
    extends MongoRepository<Product, String> {
  List<Product> findByNameContaining(String q);
}''', '''@Entity
@Table(name = "products")
public class Product {
  @Id
  @GeneratedValue(strategy = GenerationType.IDENTITY)
  private Long id;
  private String name;
  @ElementCollection
  private List<String> tags = new ArrayList<>();
  @ManyToOne
  private User owner;
}

public interface ProductRepository
    extends JpaRepository<Product, Long> {
  List<Product> findByNameContainingIgnoreCase(String q);
}''', 'java')}
{table(['Spring Data MongoDB', 'Spring Data JPA'], [
    [c('@Document'), c('@Entity') + ' + ' + c('@Table(name = "...")') + ' (import ' + c('jakarta.persistence.*') + ')'],
    [c('@Id String id'), c('@Id @GeneratedValue(strategy = GenerationType.IDENTITY) Long id') + ' (หรือ UUID)'],
    [c('MongoRepository<T, String>'), c('JpaRepository<T, Long>') + ' ชื่อ method แบบ ' + c('findByXxx') + ' ใช้ต่อได้เกือบทั้งหมด'],
    [c('@DBRef') + ' / เก็บ id ของอีก document', c('@ManyToOne') + ', ' + c('@OneToMany(mappedBy = ...)') + ', ' + c('@ManyToMany')],
    ['object ซ้อนใน document', c('@Embeddable') + ' + ' + c('@Embedded') + ' (ค่าเดียว) หรือแยก entity + ' + c('@OneToMany') + ' (หลายค่า)'],
    [c('List<String>'), c('@ElementCollection') + ' หรือ ' + c('@JdbcTypeCode(SqlTypes.JSON)') + ' เก็บเป็น jsonb'],
    [c('@Query("{ name: ?0 }")') + ' (JSON)', c('@Query("select p from Product p where p.name = ?1")') + ' (JPQL)'],
    [c('MongoTemplate'), c('EntityManager') + ' หรือ ' + c('JdbcTemplate')],
], ['38%', '62%'])}
{ul(['ทุก controller ที่รับ ' + c('@PathVariable String id') + ' เปลี่ยนเป็น ' + c('Long id'),
     'ความสัมพันธ์แบบ ' + c('@OneToMany') + ' ที่ส่งออกเป็น JSON ระวังวนซ้ำไม่จบ ใช้ ' + c('@JsonIgnore') + ' ฝั่งหนึ่ง หรือส่งเป็น DTO',
     'frontend: ถ้า id เปลี่ยนจาก string เป็นตัวเลข ให้ตรวจจุดที่เทียบหรือสร้าง URL ด้วย id'])}

<h2 class="pb">D. SQLite → PostgreSQL</h2>
<h3>D.1 Go + GORM</h3>
{code('''go get gorm.io/driver/postgres
# แล้วลบ driver เดิมออกจาก import และ go.mod
go mod tidy''', 'bash')}
{ba('''import "gorm.io/driver/sqlite"
// หรือ "github.com/glebarez/sqlite"

db, err := gorm.Open(
  sqlite.Open("app.db"), &gorm.Config{})''', '''import "gorm.io/driver/postgres"

dsn := os.Getenv("DATABASE_URL")
db, err := gorm.Open(
  postgres.Open(dsn), &gorm.Config{})''', 'go')}
{ul(['AutoMigrate ใช้ต่อได้เหมือนเดิม model ไม่ต้องแก้ (GORM แปลงชนิดข้อมูลให้)',
     'raw SQL ผ่าน GORM (' + c('db.Raw("... ?", x)') + ') ใช้ ' + c('?') + ' ต่อได้ ส่วน ' + c('database/sql') + ' / pgx ต้องใช้ ' + c('$1, $2'),
     'ไม่ต้องใช้ CGO แล้ว (mattn/go-sqlite3 ต้องใช้) Dockerfile ใช้ ' + c('CGO_ENABLED=0') + ' ได้ตามตัวอย่าง',
     'ลบไฟล์ ' + c('*.db') + ' ออกจาก repo และ volume ที่เคยใช้เก็บไฟล์ SQLite',
     'ถ้ามี "SQLite fallback" (ใช้ SQLite เมื่อไม่มี DATABASE_URL) ให้ลบทิ้ง ใช้ PostgreSQL อย่างเดียวทั้งในเครื่องและ server'])}
<h3>D.2 Node / Python / อื่น ๆ</h3>
<p>หลักเดียวกัน: เปลี่ยน driver ({c('better-sqlite3')} → {c('pg')}), connection เป็น {c('DATABASE_URL')}, placeholder {c('?')} → {c('$1')}, {c('INTEGER PRIMARY KEY AUTOINCREMENT')} → {c('SERIAL PRIMARY KEY')} และ boolean 0/1 → true/false</p>

<h2>E. Supabase → PostgreSQL ใน container</h2>
<p>Supabase คือ PostgreSQL อยู่แล้ว โค้ดที่ต่อฐานข้อมูลตรง ๆ (pg, GORM, JPA, Prisma) <b>แค่เปลี่ยน connection string</b> ส่วนที่ต้องระวังคือฟีเจอร์ที่ Supabase ให้เพิ่มจาก PostgreSQL</p>
{table(['ใช้อะไรของ Supabase', 'ต้องทำอะไร'], [
    ['ต่อฐานข้อมูลตรง (connection string)', 'เปลี่ยน ' + c('DATABASE_URL') + ' เป็นของ container (' + c('postgresql://app:...@postgres:5432/app_db') + ') ลบ ' + c('sslmode=require') + ' ออก (container ในเครื่องไม่ได้เปิด SSL)'],
    ['Spring JPA + Supabase', 'เปลี่ยน ' + c('DB_URL') + ' เป็น ' + c('jdbc:postgresql://postgres:5432/app_db') + ' และ user/password ของ container'],
    ['supabase-js query ตาราง (' + c("supabase.from('x')") + ')', 'ย้ายไปเรียก API ของ backend แทน (frontend ไม่ควรต่อฐานข้อมูลตรง)'],
    ['Supabase Auth', 'ไม่มีใน PostgreSQL ต้องทำ login ใน backend เอง (ตาราง users + bcrypt + JWT) หรือคงใช้ Supabase เฉพาะ Auth'],
    ['Supabase Storage (อัปโหลดไฟล์)', 'เก็บไฟล์ใน volume ของ backend หรือคงใช้ Supabase Storage ต่อ'],
    ['Row Level Security / Realtime', 'ไม่มีผลเมื่อเรียกผ่าน backend ต้องตรวจสิทธิ์ใน backend เอง'],
    ['ตารางที่อ้างถึง ' + c('auth.users'), 'เปลี่ยน foreign key ไปที่ตาราง users ของโปรเจกต์เอง'],
], ['34%', '66%'])}

<h2 class="pb">ย้ายข้อมูลเดิม (ถ้าจำเป็น)</h2>
<p>ข้อมูลตอนพัฒนาส่วนใหญ่เป็นข้อมูลทดสอบ <b>วิธีที่ง่ายและแนะนำคือเขียน seed script</b> (ไฟล์ที่ insert ข้อมูลตั้งต้น เช่น user admin, หมวดหมู่) แล้วรันหลังสร้างตาราง ถ้าต้องย้ายข้อมูลจริง ใช้วิธีตามตาราง</p>
{table(['จาก', 'วิธี'], [
    ['MySQL', 'ใช้ pgloader: ' + c('docker run --rm dimitri/pgloader pgloader mysql://root:1234@host.docker.internal/app_db postgresql://app:change-me@host.docker.internal:5432/app_db')],
    ['MongoDB', c('mongoexport --db app_db --collection products --jsonArray -o products.json') + ' แล้วเขียน script อ่าน JSON → insert ผ่าน repository ใหม่ (แปลง _id และ ref ให้เป็น id ใหม่)'],
    ['SQLite', 'pgloader รองรับ: ' + c('pgloader app.db postgresql://...') + ' หรือ export เป็น CSV แล้ว ' + c('\\copy') + ' ใน psql'],
    ['Supabase', c('pg_dump "<connection string ของ Supabase>" --no-owner --no-acl -n public > dump.sql') + ' แล้ว ' + c('docker exec -i dev-postgres psql -U app -d app_db < dump.sql')],
], ['16%', '84%'])}

<h2>ตรวจหลังย้าย</h2>
{ul(['grep ไม่เหลือชื่อ driver เดิม (' + c('mysql') + ', ' + c('mongoose') + ', ' + c('mongodb') + ', ' + c('sqlite') + ') ใน package.json / pom.xml / go.mod และในโค้ด',
     'เปิด backend กับฐานข้อมูลเปล่าแล้วตารางถูกสร้างครบ (B5 ของเอกสาร backend)',
     'ทดสอบทุก API ที่ frontend ใช้ (สร้าง อ่าน แก้ ลบ ค้นหา login) ผ่านหน้าเว็บจริง',
     'frontend ไม่เหลือ ' + c('_id') + ' ถ้า id เปลี่ยน',
     'ไฟล์ compose.yaml และ .env.example เหลือเฉพาะ PostgreSQL',
     'commit แล้วค่อยทำเอกสาร Docker ของ backend ต่อ'], 'check')}
"""
    return page("ฐานข้อมูลใน Docker", body)
