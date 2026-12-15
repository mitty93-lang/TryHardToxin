// SPDX-License-Identifier: MIT
package com.synthicsoft.tryhardtoxin;

import android.app.AlertDialog;
import android.view.View;
import android.view.ViewGroup;
import android.view.ViewTreeObserver;
import android.widget.Button;
import androidx.lifecycle.Lifecycle;
import androidx.test.core.app.ActivityScenario;
import androidx.test.ext.junit.runners.AndroidJUnit4;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicReference;
import org.junit.Test;
import org.junit.runner.RunWith;
import static org.junit.Assert.*;

@RunWith(AndroidJUnit4.class)
public class AuditFocusLockTest {
 private static Button find(View view,String label){
  if(view instanceof Button&&label.contentEquals(((Button)view).getText()))return (Button)view;
  if(view instanceof ViewGroup){
   ViewGroup group=(ViewGroup)view;
   for(int i=0;i<group.getChildCount();i++){
    Button found=find(group.getChildAt(i),label);
    if(found!=null)return found;
   }
  }
  return null;
 }
 @Test public void modalFocusLossClosesDetailsWithoutPausingActivity() throws Exception {
  CountDownLatch initialFocus=new CountDownLatch(1), lostFocus=new CountDownLatch(1),
     regainedFocus=new CountDownLatch(1);
  AtomicReference<AlertDialog> dialog=new AtomicReference<>();
  ViewTreeObserver.OnWindowFocusChangeListener listener=focused->{
   if(!focused)lostFocus.countDown();
   else if(lostFocus.getCount()==0)regainedFocus.countDown();
   else initialFocus.countDown();
  };
  try(ActivityScenario<MainActivity> scene=ActivityScenario.launch(MainActivity.class)){
   scene.onActivity(a->{
    View root=a.getWindow().getDecorView();
    root.getViewTreeObserver().addOnWindowFocusChangeListener(listener);
    if(root.hasWindowFocus())initialFocus.countDown();
   });
   assertTrue("dashboard gained window focus",initialFocus.await(8,TimeUnit.SECONDS));
   scene.onActivity(a->{
    View root=a.getWindow().getDecorView();
    Button reveal=find(root,"Show saved report details");
    assertNotNull(reveal);
    assertTrue(reveal.performClick());
    assertNotNull(find(root,"Hide saved report details"));
    dialog.set(a.showLimitedAuditDialog());
   });
   assertTrue("visible modal took window focus",lostFocus.await(8,TimeUnit.SECONDS));
   assertEquals(Lifecycle.State.RESUMED,scene.getState());
   scene.onActivity(a->{
    assertFalse(a.getWindow().getDecorView().hasWindowFocus());
    assertNotNull(find(a.getWindow().getDecorView(),"Show saved report details"));
    assertNull(find(a.getWindow().getDecorView(),"Hide saved report details"));
    dialog.get().dismiss();
   });
   assertTrue("dashboard regained focus",regainedFocus.await(8,TimeUnit.SECONDS));
   scene.onActivity(a->{
    View root=a.getWindow().getDecorView();
    assertNotNull(find(root,"Show saved report details"));
    assertNull(find(root,"Hide saved report details"));
    root.getViewTreeObserver().removeOnWindowFocusChangeListener(listener);
   });
  }
 }
}
