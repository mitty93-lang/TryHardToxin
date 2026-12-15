// SPDX-License-Identifier: MIT
package com.synthicsoft.tryhardtoxin;

import android.view.View;
import android.view.ViewGroup;
import android.view.WindowManager;
import android.widget.Button;
import androidx.test.core.app.ActivityScenario;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import org.junit.Test;
import org.junit.runner.RunWith;
import static org.junit.Assert.*;

@RunWith(AndroidJUnit4.class)
public class AuditScreenPrivacyTest {
 private static Button button(View view,String label){
  if(view instanceof Button&&label.contentEquals(((Button)view).getText()))return (Button)view;
  if(view instanceof ViewGroup){
   ViewGroup group=(ViewGroup)view;
   for(int i=0;i<group.getChildCount();i++){
    Button found=button(group.getChildAt(i),label);
    if(found!=null)return found;
   }
  }
  return null;
 }
 private static void assertSecure(MainActivity activity){
  assertTrue((activity.getWindow().getAttributes().flags
      & WindowManager.LayoutParams.FLAG_SECURE)!=0);
 }
 @Test public void dashboardAndExpandedReportUseSecureWindow(){
  try(ActivityScenario<MainActivity> scene=ActivityScenario.launch(MainActivity.class)){
   scene.onActivity(a->{
    assertSecure(a);
    View root=a.getWindow().getDecorView();
    Button reveal=button(root,"Show saved report details");
    assertNotNull(reveal);
    assertTrue(reveal.performClick());
    Button hide=button(root,"Hide saved report details");
    assertNotNull(hide);
    assertSecure(a);
    assertTrue(hide.performClick());
    assertSecure(a);
   });
  }
 }
}
