// SPDX-License-Identifier: MIT
package com.synthicsoft.tryhardtoxin;
import android.content.pm.PackageInfo;
import android.content.pm.PackageManager;
import android.os.Build;
import android.view.View;
import android.view.ViewGroup;
import android.widget.TextView;
import androidx.test.core.app.ActivityScenario;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import org.junit.Test;
import org.junit.runner.RunWith;
import static org.junit.Assert.*;

@RunWith(AndroidJUnit4.class)
public class DashboardEvidenceTest {
 private static TextView text(View view,String prefix){
  if(view instanceof TextView&&((TextView)view).getText().toString().startsWith(prefix))return (TextView)view;
  if(view instanceof ViewGroup){
   ViewGroup group=(ViewGroup)view;
   for(int i=0;i<group.getChildCount();i++){
    TextView match=text(group.getChildAt(i),prefix);
    if(match!=null)return match;
   }
  }
  return null;
 }
 @SuppressWarnings("deprecation")
 @Test public void localDashboardSeparatesReportedVersionAndSavedEvidence(){
  try(ActivityScenario<MainActivity> scene=ActivityScenario.launch(MainActivity.class)){
   scene.onActivity(activity->{
    final PackageInfo info;
    try{info=activity.getPackageManager().getPackageInfo(activity.getPackageName(),0);}
    catch(PackageManager.NameNotFoundException e){throw new AssertionError(e);}
    long code=Build.VERSION.SDK_INT>=28?info.getLongVersionCode():info.versionCode;
    View root=activity.getWindow().getDecorView();
    TextView summary=text(root,"Installed TryHardToxin: ");
    assertNotNull(summary);
    String report=summary.getText().toString();
    assertTrue(report.startsWith("Installed TryHardToxin: "+InstalledBuild.describe(info.versionName,code)+"\n"));
    assertTrue(report.contains("\nAndroid "+Build.VERSION.RELEASE+" / API "+Build.VERSION.SDK_INT+"\n"));
    assertTrue(report.contains("\nAudit display refreshed: "));
    assertTrue(report.contains("\nSaved Guardian report:\n"));
    assertTrue(report.contains("Details hidden"));
    TextView heading=text(root,"04 / Verify & export");
    assertNotNull(heading);
    if(Build.VERSION.SDK_INT>=28)assertTrue(heading.isAccessibilityHeading());
   });
  }
 }
}
