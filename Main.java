// AI Market OS PC Edition - Stable Java Version

import java.util.*;

public class Main {

    static String user = "Rehaan";
    static String plan = "Founder";
    static int credits = 50000;

    static ArrayList<String> logs = new ArrayList<>();

    public static void main(String[] args){

        Scanner input = new Scanner(System.in);

        startup();

        while(true){

            System.out.println("\n==== AI MARKET OS PC EDITION ====");
            System.out.println("1 Create App");
            System.out.println("2 Generate Marketing");
            System.out.println("3 Deploy Platform");
            System.out.println("4 Security Scan");
            System.out.println("5 View AI Agents");
            System.out.println("6 View Marketplace");
            System.out.println("7 View 5000 Modules Count");
            System.out.println("8 View Logs");
            System.out.println("0 Exit");

            System.out.print("Choose: ");

            if(!input.hasNextInt()){
                System.out.println("Invalid input. Please enter a number.");
                input.next();
                continue;
            }

            int choice = input.nextInt();

            if(choice==1){
                createApp();
            }

            else if(choice==2){
                marketing();
            }

            else if(choice==3){
                deploy();
            }

            else if(choice==4){
                security();
            }

            else if(choice==5){
                showAgents();
            }

            else if(choice==6){
                marketplace();
            }

            else if(choice==7){
                buildModules();
            }

            else if(choice==8){
                showLogs();
            }

            else if(choice==0){
                System.out.println("System Shutdown.");
                break;
            }

            else{
                System.out.println("Unknown option. Please choose 0-8.");
            }
        }

        input.close();
    }

    static void startup(){

        System.out.println("AI Market OS Booting...");
        System.out.println("User: "+user);
        System.out.println("Plan: "+plan);
        System.out.println("Credits: "+credits);
        System.out.println("Security: Ultra Secure");
    }

    static void createApp(){

        log("New AI App Generated");
        log("Publishing App...");
        log("App Live");
    }

    static void marketing(){

        log("Ads Created");
        log("Funnels Generated");
        log("SEO Engine Running");
    }

    static void deploy(){

        log("Cloud Initializing");
        log("Marketplace Launching");
        log("Deploy Complete");
    }

    static void security(){

        log("Threats Blocked: 0");
        log("Firewall Active");
        log("Encryption Verified");
    }

    static void showAgents(){

        for(int i=1;i<=20;i++){

            String role="Coding";

            if(i%4==1) role="Sales";
            if(i%4==2) role="Marketing";
            if(i%4==3) role="Support";

            System.out.println(
              "Agent "+i+" - "+role
            );
        }
    }

    static void marketplace(){

        String[] tools={
           "AI Code Builder $99",
           "Marketing Generator $59",
           "App Launch Engine $149",
           "SEO Machine $79"
        };

        for(String tool:tools){
            System.out.println(tool);
        }
    }

    static void buildModules(){

        int total=5000;

        System.out.println(
         "5000 Modules Activated"
        );

        System.out.println(
         "Examples:"
        );

        for(int i=1;i<=25;i++){
           System.out.println(
             "Module_"+i
           );
        }

        System.out.println(
          "Total Modules: "+total
        );
    }

    static void showLogs(){

        System.out.println("\nSYSTEM LOGS");

        for(String l:logs){
            System.out.println(l);
        }
    }

    static void log(String text){

        logs.add(text);

        System.out.println(text);
    }

}
