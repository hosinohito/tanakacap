using System;

namespace TanakaCap
{
    // Tracks elapsed missing time, never counts render frames as observations.
    public sealed class GazeLossGrace
    {
        public const float HoldSeconds=.4f;
        bool observed;
        double missingSeconds;

        public void Reset(){observed=false;missingSeconds=0;}

        public float FollowDelta(bool enabled,bool valid,float dt)
        {
            dt=Math.Max(0,dt);
            if(!enabled){Reset();return dt;}
            if(valid){observed=true;missingSeconds=0;return dt;}
            if(!observed)return dt;
            double remaining=Math.Max(0,HoldSeconds-missingSeconds);
            missingSeconds=Math.Min(HoldSeconds,missingSeconds+dt);
            return (float)Math.Max(0,dt-remaining);
        }
    }
}
