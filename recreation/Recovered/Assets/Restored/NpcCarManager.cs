using System.Collections.Generic;
using UnityEngine;

namespace ExposureUnnoticed2.Object3D.NpcCar {
// Native NpcCarManager: spawns carPrefab at spawnPoints on intervalMin..intervalMax (night variants), moves along
// spawn point forward, destroys beyond destroyDistance; MaxCarNum cap.
public class NpcCarManager : MonoBehaviour {
    public Transform[] spawnPoints;
    public GameObject carPrefab;
    public float destroyDistance = 170f;
    public float speedKmPerHour = 40f;
    public float intervalMin = 4f;
    public float intervalMax = 10f;
    public int MaxCarNum = 10;
    public float intervalMinNight = 10f;
    public float intervalMaxNight = 60f;
    public int MaxCarNumNight = 10;
    public readonly List<GameObject> CarList = new List<GameObject>();
    public bool IsNight;
    float nextSpawn;

    void Update() {
        if(!carPrefab || spawnPoints == null || spawnPoints.Length == 0) return;
        float min = IsNight ? intervalMinNight : intervalMin;
        float max = IsNight ? intervalMaxNight : intervalMax;
        int cap = IsNight ? MaxCarNumNight : MaxCarNum;
        if(Time.time < nextSpawn) {
            MoveCars();
            return;
        }
        if(CarList.Count < cap) {
            var sp = spawnPoints[Random.Range(0, spawnPoints.Length)];
            if(sp) {
                var car = Instantiate(carPrefab, sp.position, sp.rotation, transform);
                CarList.Add(car);
            }
        }
        nextSpawn = Time.time + Random.Range(min, max);
        MoveCars();
    }

    void MoveCars() {
        float speed = speedKmPerHour / 3.6f;
        for(int i = CarList.Count - 1; i >= 0; i--) {
            var car = CarList[i];
            if(!car) { CarList.RemoveAt(i); continue; }
            car.transform.position += car.transform.forward * speed * Time.deltaTime;
            if(destroyDistance > 0f && spawnPoints.Length > 0 && spawnPoints[0]) {
                if(Vector3.Distance(car.transform.position, spawnPoints[0].position) > destroyDistance) {
                    Destroy(car);
                    CarList.RemoveAt(i);
                }
            }
        }
    }
}
}
