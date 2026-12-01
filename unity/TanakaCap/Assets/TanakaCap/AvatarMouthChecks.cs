using System;
using UnityEngine;

namespace TanakaCap
{
    public partial class AvatarDriver
    {
        // Runs through the real render update, so accidentally sharing headT
        // with a mouth channel again is caught by --motion-check.
        void CheckMouthHeadIndependence()
        {
            var saved=current;
            float savedDelta=probeDelta,received=lastReceived;
            bool savedDemo=demo,savedAdaptive=adaptiveHeadFollow,savedDetail=detailedMouth;
            float[] previous={mouth,mouthWidth,mouthRound,mouthSmile,mouthLeftCorner,mouthRightCorner,mouthBow,mouthShift};
            float[] targets={.8f,-.6f,.7f,.4f,.5f,-.9f,.3f,-.7f};
            var savedHead=head.rotation;
            try
            {
                demo=false;probeDelta=1f/60;
                foreach(bool adaptive in new[]{false,true}) foreach(float yaw in new[]{0f,45f})
                {
                    adaptiveHeadFollow=adaptive;
                    head.rotation=transform.rotation*headRootRest;
                    mouth=mouthWidth=mouthRound=mouthSmile=mouthLeftCorner=mouthRightCorner=mouthBow=mouthShift=0;
                    current=new TrackingPacket{tracked=true,faceTracked=true,headTracked=true,headYaw=yaw,
                        mouth=targets[0],mouthWidth=targets[1],mouthRound=targets[2],mouthSmile=targets[3],
                        mouthContourTracked=true,mouthLeftCorner=targets[4],mouthRightCorner=targets[5],mouthBow=targets[6],mouthShift=targets[7]};
                    lastReceived=Time.unscaledTime;
                    LateUpdate();
                    float[] actual={mouth,mouthWidth,mouthRound,mouthSmile,mouthLeftCorner,mouthRightCorner,mouthBow,mouthShift};
                    for(int i=0;i<actual.Length;i++)
                        if(Mathf.Abs(actual[i]-targets[i]*MouthFollowAmount(probeDelta))>.00001f)
                            throw new Exception("Mouth timing depends on head motion/mode, channel="+i);
                }
                Debug.Log("TANAKACAP_MOUTH_HEAD_INDEPENDENCE_OK channels=8 head=still,moving follow=fixed,adaptive");
            }
            finally
            {
                current=saved;probeDelta=savedDelta;lastReceived=received;demo=savedDemo;adaptiveHeadFollow=savedAdaptive;detailedMouth=savedDetail;
                mouth=previous[0];mouthWidth=previous[1];mouthRound=previous[2];mouthSmile=previous[3];
                mouthLeftCorner=previous[4];mouthRightCorner=previous[5];mouthBow=previous[6];mouthShift=previous[7];head.rotation=savedHead;
            }
        }
    }
}
