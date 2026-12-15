package com.synthicsoft.tryhardtoxin;
import java.util.ArrayList;
import java.util.List;
import static com.synthicsoft.tryhardtoxin.UpdateScreenRoute.*;
class UpdateScreenRouteTest {
 static void check(List<Attempt> attempts,Outcome expected,int count){
  List<Screen> tried=new ArrayList<>();
  Outcome value=UpdateScreenRoute.launch(s->{tried.add(s);return attempts.get(tried.size()-1);});
  if(value!=expected || tried.size()!=count || !tried.equals(List.of(Screen.values()).subList(0,count)))
   throw new AssertionError(value+" "+tried);
 }
 public static void main(String[] args){
  check(List.of(Attempt.OPENED),Outcome.UPDATES,1);
  check(List.of(Attempt.MISSING,Attempt.OPENED),Outcome.DEVICE_INFO,2);
  check(List.of(Attempt.MISSING,Attempt.MISSING,Attempt.OPENED),Outcome.SETTINGS,3);
  check(List.of(Attempt.MISSING,Attempt.MISSING,Attempt.MISSING),Outcome.UNAVAILABLE,3);
  check(List.of(Attempt.MISSING,Attempt.DENIED),Outcome.DENIED,2);
  System.out.println("5 Java update Settings routing checks passed");
 }
}
