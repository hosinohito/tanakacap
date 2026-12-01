using System;
using UnityEngine;

namespace TanakaCap
{
    // A capture-space origin, not a rendering camera. Preview framing must never
    // move the performer or change the face-size distance calibration.
    public sealed class CaptureCameraReference : MonoBehaviour
    {
        public float VerticalFov { get; private set; }
        public float Aspect { get; private set; }
        public static CaptureCameraReference GetOrCreate(Camera preview)
        {
            var existing=FindObjectOfType<CaptureCameraReference>();
            if(existing)return existing;
            if(!preview)return null;
            var reference=new GameObject("Capture Camera Reference").AddComponent<CaptureCameraReference>();
            reference.transform.SetPositionAndRotation(preview.transform.position,preview.transform.rotation);
            reference.VerticalFov=preview.fieldOfView;
            // Output dimensions are fixed at startup; do not learn the OS window's
            // temporary aspect while Unity is still applying SetResolution.
            int width=0,height=1080;var args=Environment.GetCommandLineArgs();
            int h=Array.IndexOf(args,"--output-height"),w=Array.IndexOf(args,"--output-width");
            if(h>=0&&h+1<args.Length&&int.TryParse(args[h+1],out int requestedHeight)&&requestedHeight>=64)height=requestedHeight;
            if(w>=0&&w+1<args.Length&&int.TryParse(args[w+1],out int requestedWidth)&&requestedWidth>=64)width=requestedWidth;
            reference.Aspect=(width>0?width:height*16/9)/(float)height;
            return reference;
        }

        public Vector3 WorldToViewportPoint(Vector3 point)
        {
            var local=transform.InverseTransformPoint(point);
            float halfHeight=local.z*Mathf.Tan(VerticalFov*Mathf.Deg2Rad*.5f);
            if(Mathf.Abs(halfHeight)<1e-8f)return new Vector3(.5f,.5f,local.z);
            return new Vector3(.5f+local.x/(2*halfHeight*Aspect),.5f+local.y/(2*halfHeight),local.z);
        }

        public Vector3 ViewportToWorldPoint(Vector3 point)
        {
            float halfHeight=point.z*Mathf.Tan(VerticalFov*Mathf.Deg2Rad*.5f);
            return transform.TransformPoint(new Vector3((point.x-.5f)*2*halfHeight*Aspect,(point.y-.5f)*2*halfHeight,point.z));
        }
    }
}
