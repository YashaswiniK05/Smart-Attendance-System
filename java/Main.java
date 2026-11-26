import java.nio.file.*;
import java.util.*;
import java.time.LocalDate;
import java.io.IOException;

abstract class Person {
    private final String id, name;
    Person(String id, String name) { this.id=id; this.name=name; }
    public String getId(){return id;}
    public String getName(){return name;}
    public abstract String row();
}
class Student extends Person {
    private final String department;
    Student(String id,String name,String department){super(id,name);this.department=department;}
    @Override public String row(){return getId()+"\t"+getName()+"\t"+department;}
}
class Attendance {
    private final String id,date,status;
    Attendance(String id,String date,String status){this.id=id;this.date=date;this.status=status;}
    public String row(){return id+"\t"+date+"\t"+status;}
}
class AttendanceManager {
    private final Path students, records;
    AttendanceManager(Path root) throws IOException {
        Files.createDirectories(root); students=root.resolve("students.tsv"); records=root.resolve("attendance.tsv");
    }
    private List<String> read(Path p) throws IOException {return Files.exists(p)?Files.readAllLines(p):new ArrayList<>();}
    private void save(Path p,List<String> rows) throws IOException {Path tmp=Files.createTempFile(p.getParent(),"save-",".tmp");Files.write(tmp,rows);Files.move(tmp,p,StandardCopyOption.REPLACE_EXISTING);}
    private boolean exists(String id) throws IOException {return read(students).stream().anyMatch(s->s.split("\t",-1)[0].equals(id));}
    void add(String id,String name,String dept) throws IOException {
        if(exists(id)) throw new IllegalArgumentException("Student ID already exists");
        List<String> rows=read(students); Person s=new Student(id,name,dept); rows.add(s.row());save(students,rows);
    }
    void mark(String id,String date,String status) throws IOException {
        if(!exists(id)) throw new IllegalArgumentException("Unknown student");
        if(LocalDate.parse(date).isAfter(LocalDate.now())) throw new IllegalArgumentException("Future date not allowed");
        if(!List.of("Present","Absent").contains(status)) throw new IllegalArgumentException("Invalid status");
        List<String> rows=read(records);rows.removeIf(s->s.startsWith(id+"\t"+date+"\t"));rows.add(new Attendance(id,date,status).row());save(records,rows);
    }
    void list(boolean attendance) throws IOException {for(String s:read(attendance?records:students))System.out.println(s);}
}
public class Main {
    public static void main(String[] args){
        try {
            if(args.length<2) throw new IllegalArgumentException("Missing command");
            for(int i=2;i<args.length;i++){args[i]=args[i].trim();if(args[i].isEmpty()||args[i].matches("(?s).*[\\t\\r\\n].*"))throw new IllegalArgumentException("Invalid or empty input");}
            AttendanceManager m=new AttendanceManager(Paths.get(args[0]));
            switch(args[1]){
                case "add": if(args.length!=5)throw new IllegalArgumentException("Missing fields");m.add(args[2],args[3],args[4]);break;
                case "mark": if(args.length!=5)throw new IllegalArgumentException("Missing fields");m.mark(args[2],args[3],args[4]);break;
                case "students":m.list(false);break;
                case "records":m.list(true);break;
                default:throw new IllegalArgumentException("Unknown command");
            }
        }catch(Exception e){System.err.println(e.getMessage());System.exit(1);}
    }
}
