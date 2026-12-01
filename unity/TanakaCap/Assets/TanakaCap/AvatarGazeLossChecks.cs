using System;
using UnityEngine;

namespace TanakaCap
{
    public partial class AvatarDriver
    {
        void CheckGazeLossHold()
        {
            var saved=gazeAngles;bool enabled=gazeEnabled;
            var preview=Camera.main;var position=preview.transform.position;var rotation=preview.transform.rotation;
            try
            {
                gazeEnabled=true;
                foreach(int fps in new[]{30,60,120})
                {
                    gazeLossGrace.Reset();gazeAngles=new Vector2(11,7);
                    var cameraTarget=CameraGazeTarget();
                    // Before any observation there is no measured direction to hold.
                    DriveGaze(null,false,.1f);
                    if(Vector2.Distance(gazeAngles,Vector2.Lerp(new Vector2(11,7),cameraTarget,1-Mathf.Exp(-.2f)))>1e-5f)
                        throw new Exception("Initial unobserved gaze incorrectly held");
                    var packet=new TrackingPacket{gazeTracked=true,gazeYaw=4,gazePitch=-3};
                    // A low-rate source repeats its cached valid sample between observations.
                    for(int i=0;i<fps/5;i++)DriveGaze(packet,true,1f/fps);
                    var held=gazeAngles;
                    for(int i=0;i<fps/5;i++)DriveGaze(new TrackingPacket(),true,1f/fps);
                    if(gazeAngles!=held)throw new Exception("200 ms explicit gaze loss moved eyes");
                    // Preview changes must not alter the held head-relative direction.
                    preview.transform.SetPositionAndRotation(position+Vector3.right,Quaternion.Euler(20,30,10)*rotation);
                    DriveGaze(packet,false,.1f); // stream loss follows the same timer
                    if(gazeAngles!=held)throw new Exception("Short stream loss or preview motion moved eyes");
                    DriveGaze(null,false,.3f); // total .6 s: return only for .2 s
                    var expected=Vector2.Lerp(held,cameraTarget,1-Mathf.Exp(-.4f));
                    if(Vector2.Distance(gazeAngles,expected)>1e-4f)
                        throw new Exception("Gaze grace boundary consumed incorrect delta");
                    var before=gazeAngles;
                    packet.gazeYaw=-3;packet.gazePitch=2;
                    DriveGaze(packet,true,1f/fps);
                    var trackedTarget=FacialExaggeration.GazeTarget(new Vector2(-3,2),gazeGain*exaggeration.EyeGain,legacyGazeResponse);
                    if(Vector2.Distance(gazeAngles,Vector2.Lerp(before,trackedTarget,1-Mathf.Exp(-22f/fps)))>1e-5f)
                        throw new Exception("Gaze reacquisition changed normal response");
                    held=gazeAngles;DriveGaze(null,false,.3f);
                    if(gazeAngles!=held)throw new Exception("Reacquisition did not renew loss grace");
                    gazeEnabled=false;DriveGaze(null,false,.1f);
                    if(Vector2.Distance(gazeAngles,held*Mathf.Exp(-.2f))>1e-5f)
                        throw new Exception("Explicit gaze off must return without holding");
                    gazeEnabled=true;preview.transform.SetPositionAndRotation(position,rotation);
                }
                Debug.Log("TANAKACAP_GAZE_LOSS_HOLD_OK hold=.4s fps=30,60,120 initial/short/long/stream/reacquire/disable/preview");
            }
            finally
            {
                preview.transform.SetPositionAndRotation(position,rotation);
                gazeEnabled=enabled;gazeAngles=saved;gazeLossGrace.Reset();DriveGaze(null,false,0);
            }
        }
    }
}
