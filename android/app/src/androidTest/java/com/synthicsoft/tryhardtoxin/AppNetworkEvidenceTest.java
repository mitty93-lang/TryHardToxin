// SPDX-License-Identifier: MIT
package com.synthicsoft.tryhardtoxin;

import android.Manifest;
import android.content.pm.PackageInfo;
import android.content.pm.PackageManager;
import android.view.View;
import android.view.ViewGroup;
import android.widget.TextView;
import androidx.test.core.app.ActivityScenario;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import java.util.Arrays;
import org.junit.Test;
import org.junit.runner.RunWith;
import static org.junit.Assert.*;

@RunWith(AndroidJUnit4.class)
public class AppNetworkEvidenceTest {
 private static boolean hasExactLine(View view,String line){
  if(view instanceof TextView&&Arrays.asList(((TextView)view).getText().toString().split("\n"))
      .contains(line))return true;
  if(view instanceof ViewGroup){
   ViewGroup group=(ViewGroup)view;
   for(int i=0;i<group.getChildCount();i++)if(hasExactLine(group.getChildAt(i),line))return true;
  }
  return false;
 }
 @SuppressWarnings("deprecation")
 @Test public void installedAppHasNoInternetPermissionAndDashboardReportsIt(){
  try(ActivityScenario<MainActivity> scene=ActivityScenario.launch(MainActivity.class)){
   scene.onActivity(a->{
    PackageManager manager=a.getPackageManager();
    try {
     PackageInfo own=manager.getPackageInfo(a.getPackageName(),PackageManager.GET_PERMISSIONS);
     assertFalse(own.requestedPermissions!=null&&Arrays.asList(own.requestedPermissions)
         .contains(Manifest.permission.INTERNET));
    } catch(PackageManager.NameNotFoundException missing){throw new AssertionError(missing);}
    assertEquals(PackageManager.PERMISSION_DENIED,
        manager.checkPermission(Manifest.permission.INTERNET,a.getPackageName()));
    assertTrue(hasExactLine(a.getWindow().getDecorView(),
        "This app's Internet permission: not granted"));
   });
  }
 }
}
