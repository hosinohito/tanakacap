using System;
using System.IO;
using System.Security.Cryptography;
using System.Text;
using UnityEngine;
namespace TanakaCap {
 // Window controls are not drawn into the explicit OBS render texture.
 public sealed class AvatarFraming:MonoBehaviour {
  public const float MinimumZoom=-1.4f,MaximumZoom=1f;
  [Serializable] public class Settings { public float height,zoom,fov=35,yaw,pitch,roll; public Vector3 travel; }
  Camera cameraComponent;Vector3 rest;Quaternion restRotation;Settings settings=new Settings();string path;bool expanded=true;Font uiFont;
  float appliedHeight,appliedZoom,appliedFov,restFov;bool rotating;
  public bool IsNavigating => rotating;
  bool autoSaveReady,dirty,saveErrorReported;float nextSave;
  const int PanelHeight=287;
  void Start(){
   cameraComponent=GetComponent<Camera>();rest=transform.position;restRotation=transform.rotation;
   CaptureCameraReference.GetOrCreate(cameraComponent);
   restFov=cameraComponent.fieldOfView;settings.fov=restFov;
   if(!GetComponent<AvatarWindow>())gameObject.AddComponent<AvatarWindow>();
   uiFont=Font.CreateDynamicFontFromOSFont(new[]{"Yu Gothic UI","Meiryo","Arial"},14);
   var args=Environment.GetCommandLineArgs();int index=Array.IndexOf(args,"--avatar");
   string avatar=index>=0&&index+1<args.Length?Path.GetFullPath(args[index+1]):"default";
   string key;using(var sha=SHA256.Create())key=BitConverter.ToString(sha.ComputeHash(Encoding.UTF8.GetBytes(avatar.ToLowerInvariant()))).Replace("-","");
   path=Path.Combine(Application.persistentDataPath,"framing-"+key+".json");
   int check=Array.IndexOf(args,"--framing-check");
   if(check>=0&&check+1<args.Length){
    path=Path.GetFullPath(args[check+1]);
    if(File.Exists(path))throw new Exception("Framing check requires a new output path");
    settings.height=.2f;settings.zoom=.15f;settings.fov=45;Apply();Save();
    var loaded=JsonUtility.FromJson<Settings>(File.ReadAllText(path));
    if(loaded.height!=.2f||loaded.zoom!=.15f||loaded.fov!=45||cameraComponent.fieldOfView!=45||(transform.position-(rest+transform.up*.2f-transform.forward*.15f)).magnitude>1e-5f)throw new Exception("Framing save/movement failed");
    var capture=CaptureCameraReference.GetOrCreate(cameraComponent);var capturePosition=capture.transform.position;var captureRotation=capture.transform.rotation;float captureFov=capture.VerticalFov;
    settings.travel=new Vector3(.3f,.1f,-.2f);settings.yaw=42;settings.pitch=-17;settings.roll=23;Apply();Save();
    loaded=JsonUtility.FromJson<Settings>(File.ReadAllText(path));
    if(loaded.travel!=settings.travel||loaded.yaw!=42||loaded.pitch!=-17||loaded.roll!=23)throw new Exception("Free camera persistence failed");
    if(capture.transform.position!=capturePosition||capture.transform.rotation!=captureRotation||capture.VerticalFov!=captureFov)throw new Exception("Framing changed capture reference");
    ResetFraming();if(File.Exists(path)||(transform.position-rest).magnitude>1e-5f||Quaternion.Angle(transform.rotation,restRotation)>.01f||cameraComponent.fieldOfView!=restFov||settings.travel!=Vector3.zero)throw new Exception("Front/framing reset failed");
    if(Navigate(new Vector2(20,10),Vector3.forward,false,false,1)||settings.travel!=Vector3.zero||settings.yaw!=0||settings.pitch!=0)throw new Exception("Navigation moved without right button");
    if(!Navigate(new Vector2(20,10),Vector3.forward,true,false,1)||settings.travel.z<=0||settings.yaw==0||settings.pitch==0)throw new Exception("Held right button did not navigate");
    rotating=true;Cursor.lockState=CursorLockMode.Locked;Cursor.visible=false;OnApplicationFocus(false);
    if(rotating||Cursor.lockState!=CursorLockMode.None||!Cursor.visible)throw new Exception("Free camera did not release cursor on focus loss");
    autoSaveReady=true;Apply();FlushSave(true);
    if(!File.Exists(path))throw new Exception("Camera auto-save did not create settings");
    string savedText=File.ReadAllText(path);var savedPosition=transform.position;var savedRotation=transform.rotation;
    settings=new Settings{fov=restFov};Apply();LoadFraming();FlushSave(true);
    if(Vector3.Distance(savedPosition,transform.position)>1e-5f||Quaternion.Angle(savedRotation,transform.rotation)>.01f)throw new Exception("Camera restore changed saved pose");
    if(File.ReadAllText(path)!=savedText)throw new Exception("Camera startup overwrote saved framing");
    ResetFraming();
    FlushSave(true);if(File.Exists(path))throw new Exception("Reset re-saved stale camera settings");
    settings.yaw=47;settings.travel=Vector3.one;LoadFraming();
    if(Vector3.Distance(transform.position,rest)>1e-5f||Quaternion.Angle(transform.rotation,restRotation)>.01f||cameraComponent.fieldOfView!=restFov)throw new Exception("Restart after reset restored a stale pose");
    autoSaveReady=false;
    Debug.Log("TANAKACAP_FRAMING_CHECK_OK");enabled=false;return;
   }
   // Offline comparisons always start at the shared original composition.
   if(Array.IndexOf(args,"--render-replay")>=0){enabled=false;return;}
   LoadFraming();
  }
  void LoadFraming(){
   autoSaveReady=false;dirty=false;settings=new Settings{fov=restFov};
   if(File.Exists(path))try{settings=JsonUtility.FromJson<Settings>(File.ReadAllText(path))??new Settings();}catch(Exception e){Debug.LogWarning("Framing settings: "+e.Message);}
   if(float.IsNaN(settings.height)||float.IsInfinity(settings.height)||float.IsNaN(settings.zoom)||float.IsInfinity(settings.zoom))settings=new Settings();
   if(settings.fov<=0||float.IsNaN(settings.fov)||float.IsInfinity(settings.fov))settings.fov=restFov;
   if(!Finite(settings.yaw)||!Finite(settings.pitch)||!Finite(settings.roll)||!Finite(settings.travel.x)||!Finite(settings.travel.y)||!Finite(settings.travel.z)){settings.yaw=settings.pitch=settings.roll=0;settings.travel=Vector3.zero;}
   Apply();
   autoSaveReady=true;
  }
  void Apply(){
   settings.height=Mathf.Clamp(settings.height,-.6f,.6f);settings.zoom=Mathf.Clamp(settings.zoom,MinimumZoom,MaximumZoom);
   settings.fov=Mathf.Clamp(settings.fov,15,80);cameraComponent.fieldOfView=settings.fov;
   settings.pitch=Mathf.Clamp(settings.pitch,-89,89);settings.yaw=Mathf.DeltaAngle(0,settings.yaw);settings.roll=Mathf.DeltaAngle(0,settings.roll);
   var next=rest+restRotation*(Vector3.up*settings.height-Vector3.forward*settings.zoom+settings.travel);
   transform.rotation=restRotation*Quaternion.Euler(settings.pitch,settings.yaw,settings.roll);
   transform.position=next;appliedHeight=settings.height;appliedZoom=settings.zoom;appliedFov=settings.fov;
   var output=GetComponent<AlphaOutput>();if(output)output.FramingChanged();
   if(autoSaveReady){dirty=true;nextSave=Time.unscaledTime+.5f;}
  }
  public bool OverControls(){
   var mouse=new Vector2(Input.mousePosition.x,Screen.height-Input.mousePosition.y);
   return enabled&&expanded&&new Rect(Screen.width-282,12,270,PanelHeight).Contains(mouse);
  }
  void Update(){
   bool escape=Input.GetKeyDown(KeyCode.Escape);
   if(escape){expanded=!expanded;EndNavigation();}
   if(!escape&&Application.isFocused&&Input.GetMouseButtonDown(1)&&!OverControls()){
    Cursor.lockState=CursorLockMode.Locked;Cursor.visible=false;rotating=true;
   }
   if(!Input.GetMouseButton(1)||!Application.isFocused||(rotating&&Cursor.lockState!=CursorLockMode.Locked))EndNavigation();
   if(rotating||!OverControls()){
    var direction=new Vector3((Input.GetKey(KeyCode.D)?1:0)-(Input.GetKey(KeyCode.A)?1:0),(Input.GetKey(KeyCode.E)?1:0)-(Input.GetKey(KeyCode.Q)?1:0),(Input.GetKey(KeyCode.W)?1:0)-(Input.GetKey(KeyCode.S)?1:0));
    // Mouse axes continue accumulating while the cursor is locked at the center.
    // InputManager mouse sensitivity is 0.1, so restore pixel-like units here.
    var mouseDelta=new Vector2(Input.GetAxisRaw("Mouse X"),Input.GetAxisRaw("Mouse Y"))*10;
    bool changed=Navigate(mouseDelta,direction,rotating&&!Input.GetMouseButtonDown(1),Input.GetKey(KeyCode.LeftShift)||Input.GetKey(KeyCode.RightShift),Time.unscaledDeltaTime);
    float scroll=Input.mouseScrollDelta.y;
    if(scroll!=0){
     if(Input.GetKey(KeyCode.LeftControl)||Input.GetKey(KeyCode.RightControl))settings.fov-=scroll*2;
     else if(Input.GetKey(KeyCode.LeftAlt)||Input.GetKey(KeyCode.RightAlt))settings.roll+=scroll*3;
     else settings.zoom-=scroll*.05f;
     changed=true;
    }
    if(changed)Apply();
   }
   FlushSave(false);
  }
  void EndNavigation(){
   if(!rotating)return;
   rotating=false;Cursor.lockState=CursorLockMode.None;Cursor.visible=true;
  }
  bool Navigate(Vector2 mouseDelta,Vector3 direction,bool rightHeld,bool shift,float dt){
   // Both mouse look and free flight require a right press begun outside the UI.
   if(!rightHeld)return false;
   if(shift)settings.height-=mouseDelta.y/Mathf.Max(Screen.height,1)*1.2f;
   else {settings.yaw+=mouseDelta.x*.2f;settings.pitch-=mouseDelta.y*.2f;}
   var rotation=Quaternion.Euler(Mathf.Clamp(settings.pitch,-89,89),settings.yaw,settings.roll);
   settings.travel+=rotation*Vector3.ClampMagnitude(direction,1)*Mathf.Max(0,dt)*.5f;
   return mouseDelta.sqrMagnitude>0||direction.sqrMagnitude>0;
  }
  void Save(){
   try{
    Directory.CreateDirectory(Path.GetDirectoryName(path));var temporary=path+".tmp";
    File.WriteAllText(temporary,JsonUtility.ToJson(settings));
    if(File.Exists(path))File.Replace(temporary,path,null);else File.Move(temporary,path);
    dirty=false;saveErrorReported=false;
   }
   catch(Exception e){nextSave=Time.unscaledTime+2;if(!saveErrorReported){Debug.LogError("Camera framing could not be saved: "+e.Message);saveErrorReported=true;}}
  }
  void FlushSave(bool force){if(autoSaveReady&&dirty&&(force||Time.unscaledTime>=nextSave))Save();}
  void OnApplicationFocus(bool focused){if(!focused){EndNavigation();FlushSave(true);}}
  void OnDisable(){EndNavigation();FlushSave(true);}
  void OnApplicationQuit(){EndNavigation();FlushSave(true);}
  static bool Finite(float value){return !float.IsNaN(value)&&!float.IsInfinity(value);}
  void ResetFraming(){
   settings=new Settings{fov=restFov};Apply();
   try{if(File.Exists(path))File.Delete(path);dirty=false;saveErrorReported=false;}
   catch(Exception e){Debug.LogError("Camera framing could not be reset on disk: "+e.Message);}
  }
  void OnGUI(){
   var oldFont=GUI.skin.font;if(uiFont)GUI.skin.font=uiFont;
   if(!expanded){GUI.skin.font=oldFont;return;}
   bool wasEnabled=GUI.enabled;GUI.enabled=wasEnabled&&!rotating;
   GUI.Box(new Rect(Screen.width-282,12,270,PanelHeight),"");
   GUI.Label(new Rect(Screen.width-270,22,250,22),"上下");
   settings.height=GUI.HorizontalSlider(new Rect(Screen.width-270,52,242,20),settings.height,-.6f,.6f);
   GUI.Label(new Rect(Screen.width-270,74,250,22),"寄り・引き");
   settings.zoom=GUI.HorizontalSlider(new Rect(Screen.width-270,104,242,20),settings.zoom,MinimumZoom,MaximumZoom);
   GUI.Label(new Rect(Screen.width-270,126,250,22),"FOV  "+settings.fov.ToString("F1")+"°");
   settings.fov=GUI.HorizontalSlider(new Rect(Screen.width-270,156,242,20),settings.fov,15,80);
   if(settings.height!=appliedHeight||settings.zoom!=appliedZoom||settings.fov!=appliedFov)Apply();
   if(GUI.Button(new Rect(Screen.width-270,185,110,30),"保存"))Save();
   if(GUI.Button(new Rect(Screen.width-150,185,110,30),"正面リセット"))ResetFraming();
   GUI.Label(new Rect(Screen.width-270,222,250,20),"右ドラッグ：視点 / Shift：上下");
   GUI.Label(new Rect(Screen.width-270,243,250,20),"右ボタン＋WASD・QE：移動");
   GUI.Label(new Rect(Screen.width-270,264,250,20),"Alt＋ホイール：ロール");
   GUI.enabled=wasEnabled;GUI.skin.font=oldFont;
  }
 }
}
