using System;
using UnityEngine;

namespace TanakaCap
{
    public partial class AvatarDriver
    {
        void CheckEyelidHeadIndependence()
        {
            var saved=current;
            float savedDelta=probeDelta,received=lastReceived,savedLeft=blinkLeft,savedRight=blinkRight;
            bool savedDemo=demo,savedAdaptive=adaptiveHeadFollow;
            var savedHead=head.rotation;
            try
            {
                demo=false;
                foreach(int fps in new[]{30,60,120})
                foreach(bool adaptive in new[]{false,true})
                foreach(float yaw in new[]{0f,45f})
                foreach(bool leftOnly in new[]{true,false})
                {
                    probeDelta=1f/fps;adaptiveHeadFollow=adaptive;
                    head.rotation=transform.rotation*headRootRest;
                    blinkLeft=blinkRight=0;
                    current=new TrackingPacket{tracked=true,faceTracked=true,headTracked=true,headYaw=yaw,
                        leftBlink=leftOnly?1:0,rightBlink=leftOnly?0:1};
                    lastReceived=Time.unscaledTime;
                    for(int i=0;i<fps/10;i++)LateUpdate();
                    float closed=leftOnly?blinkLeft:blinkRight;
                    float opposite=leftOnly?blinkRight:blinkLeft;
                    if(Mathf.Abs(closed-(1-Mathf.Exp(-4.5f)))>.00001f||opposite!=0)
                        throw new Exception("Eyelid closure depends on head/mode/fps or opposite eye");
                    current.faceTracked=false;
                    LateUpdate();
                    if((leftOnly?blinkLeft:blinkRight)!=closed||(leftOnly?blinkRight:blinkLeft)!=0)
                        throw new Exception("Lost eyelids must hold independently");
                    current.faceTracked=true;current.leftBlink=current.rightBlink=0;
                    for(int i=0;i<fps/10;i++)LateUpdate();
                    float opened=leftOnly?blinkLeft:blinkRight;
                    if(Mathf.Abs(opened-closed*Mathf.Exp(-4.5f))>.00001f||(leftOnly?blinkRight:blinkLeft)!=0)
                        throw new Exception("Eyelid reopening must be prompt and independent");
                }
                Debug.Log("TANAKACAP_EYELID_HEAD_INDEPENDENCE_OK sides=left,right head=still,moving follow=fixed,adaptive fps=30,60,120 close/open/loss");
            }
            finally
            {
                current=saved;probeDelta=savedDelta;lastReceived=received;demo=savedDemo;adaptiveHeadFollow=savedAdaptive;
                blinkLeft=savedLeft;blinkRight=savedRight;head.rotation=savedHead;
            }
        }
    }
}
